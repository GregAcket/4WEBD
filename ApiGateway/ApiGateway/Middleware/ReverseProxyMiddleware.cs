using ApiGateway.Configuration;

namespace ApiGateway.Middleware;

public class ReverseProxyMiddleware(RequestDelegate next, IHttpClientFactory httpClientFactory)
{
    private static readonly List<ServiceRoute> _routes = ConfigRoute.GetRoutes();

    public async Task InvokeAsync(HttpContext context)
    {
        var path = context.Request.Path.Value ?? "";

        // Trouver la route correspondante (du plus spécifique au plus général)
        var route = _routes
            .OrderByDescending(r => r.Path.Length)
            .FirstOrDefault(r => path.StartsWith(r.Path, StringComparison.OrdinalIgnoreCase));

        if (route is null)
        {
            context.Response.StatusCode = StatusCodes.Status404NotFound;
            await context.Response.WriteAsync("No route found.");
            return;
        }

        // Si la route requiert auth pour cette méthode et que l'user n'est pas authentifié
        if (route.IsAuthRequired(context.Request.Method) && !(context.User.Identity?.IsAuthenticated ?? false))
        {
            context.Response.StatusCode = StatusCodes.Status401Unauthorized;
            return;
        }

        await ForwardRequestAsync(context, route.TargetUrl);
    }

    private async Task ForwardRequestAsync(HttpContext context, string targetBaseUrl)
    {
        var httpClient = httpClientFactory.CreateClient("proxy");

        // Construire l'URL cible
        var targetUri = new Uri(targetBaseUrl.TrimEnd('/') + context.Request.Path + context.Request.QueryString);

        // Copier la requête
        var requestMessage = new HttpRequestMessage
        {
            Method = new HttpMethod(context.Request.Method),
            RequestUri = targetUri,
        };

        // Copier le body (pour POST/PUT/PATCH)
        if (context.Request.ContentLength > 0 || context.Request.Headers.TransferEncoding.Count > 0)
        {
            requestMessage.Content = new StreamContent(context.Request.Body);
            if (context.Request.ContentType is not null)
                requestMessage.Content.Headers.ContentType =
                    System.Net.Http.Headers.MediaTypeHeaderValue.Parse(context.Request.ContentType);
        }

        // Copier les headers (sauf ceux gérés par HttpClient)
        foreach (var (key, value) in context.Request.Headers)
        {
            if (key.StartsWith("Content-", StringComparison.OrdinalIgnoreCase)) continue;
            requestMessage.Headers.TryAddWithoutValidation(key, value.ToArray());
        }

        // Ajouter un header pour que les services sachent que la requête vient du gateway
        // et transmettre l'identité validée (évite de re-valider le JWT downstream)
        if (context.User.Identity?.IsAuthenticated == true)
        {
            requestMessage.Headers.TryAddWithoutValidation(
                "X-User-Id",
                context.User.FindFirst("sub")?.Value ?? "");
            requestMessage.Headers.TryAddWithoutValidation(
                "X-User-Role",
                context.User.FindFirst(System.Security.Claims.ClaimTypes.Role)?.Value ?? "");
            requestMessage.Headers.TryAddWithoutValidation(
                "X-Stripe-Customer-Id",
                context.User.FindFirst("stripe_customer_id")?.Value ?? "");
        }

        try
        {
            var response = await httpClient.SendAsync(
                requestMessage,
                HttpCompletionOption.ResponseHeadersRead,
                context.RequestAborted);

            // Copier la réponse
            context.Response.StatusCode = (int)response.StatusCode;

            // Transfer-Encoding et Content-Length sont gérés par ASP.NET Core —
            // les forwarder causerait un body mal-encodé vu par Nginx
            var skipHeaders = new HashSet<string>(StringComparer.OrdinalIgnoreCase)
            {
                "Transfer-Encoding", "Content-Length", "Keep-Alive", "Connection"
            };

            foreach (var (key, value) in response.Headers)
                if (!skipHeaders.Contains(key))
                    context.Response.Headers.TryAdd(key, value.ToArray());

            foreach (var (key, value) in response.Content.Headers)
                if (!skipHeaders.Contains(key))
                    context.Response.Headers.TryAdd(key, value.ToArray());

            await response.Content.CopyToAsync(context.Response.Body);
        }
        catch (HttpRequestException)
        {
            context.Response.StatusCode = StatusCodes.Status502BadGateway;
            await context.Response.WriteAsync("Downstream service unavailable.");
        }
    }
}