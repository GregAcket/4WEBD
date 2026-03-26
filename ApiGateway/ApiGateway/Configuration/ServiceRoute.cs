namespace ApiGateway.Configuration;

public class ServiceRoute
{
    public string Path { get; set; } = string.Empty;
    public string TargetUrl { get; set; } = string.Empty;
    public bool RequiresAuth { get; set; } = false;

    /// <summary>
    /// If set, only these HTTP methods require authentication (overrides RequiresAuth for other methods).
    /// </summary>
    public HashSet<string>? AuthRequiredMethods { get; set; }

    public bool IsAuthRequired(string httpMethod) =>
        AuthRequiredMethods?.Contains(httpMethod.ToUpperInvariant()) ?? RequiresAuth;
}
