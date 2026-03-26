using System.Globalization;
using System.Text;
using System.Threading.RateLimiting;
using ApiGateway;
using ApiGateway.Middleware;
using Microsoft.AspNetCore.RateLimiting;
using Microsoft.IdentityModel.Tokens;
using DotNetEnv;
using Microsoft.AspNetCore.Authentication.JwtBearer;

#region Main

Env.Load("../../.env");

var builder = WebApplication.CreateBuilder(args);

// Configuration de l'application
builder.ConfigureApplication();

// Configuration de tous les services
builder.ConfigureServices();

// Génération de l'application
var app = builder.Build();

// Configuration des middlewares
app.ConfigureMiddleWares();

await app.RunAsync();

#endregion


namespace ApiGateway
{

    #region Application

    public static class ApplicationConfiguration
    {
        public static void ConfigureApplication(this WebApplicationBuilder builder)
        {
            const string CULTURE = "fr-FR";

            CultureInfo.DefaultThreadCurrentCulture = new(CULTURE);
            CultureInfo.DefaultThreadCurrentUICulture = new(CULTURE);
            CultureInfo.CurrentCulture = new(CULTURE);
            CultureInfo.CurrentUICulture = new(CULTURE);

            builder.Configuration.AddEnvironmentVariables();
        }
    }

    #endregion

    #region Services

    public static class ServiceConfiguration
    {
        public static void ConfigureServices(this WebApplicationBuilder builder)
        {
            // HttpClient pour le forwarding vers les services downstream
            builder.Services.AddHttpClient("proxy", client =>
            {
                client.Timeout = TimeSpan.FromSeconds(30);
            });

            builder.Services.AddAuthorization();

            builder.Services.AddRateLimiter(options =>
            {
                options.AddFixedWindowLimiter("Fixed", config =>
                {
                    config.Window = TimeSpan.FromMinutes(1);
                    config.PermitLimit = 100;
                    config.QueueProcessingOrder = QueueProcessingOrder.OldestFirst;
                    config.QueueLimit = 0;
                });
            });

            // JWT Bearer token authentication
            var jwtKey = Environment.GetEnvironmentVariable("JWT_KEY")
                ?? throw new InvalidOperationException("JWT_KEY environment variable is not set.");
            var jwtIssuer = Environment.GetEnvironmentVariable("JWT_ISSUER")
                ?? throw new InvalidOperationException("JWT_ISSUER environment variable is not set.");
            var jwtAudience = Environment.GetEnvironmentVariable("JWT_AUDIENCE")
                ?? throw new InvalidOperationException("JWT_AUDIENCE environment variable is not set.");

            builder.Services
                .AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
                .AddJwtBearer(options =>
                {
                    options.RequireHttpsMetadata = false;
                    options.SaveToken = false;
                    options.MapInboundClaims = false;
                    options.TokenValidationParameters = new TokenValidationParameters
                    {
                        ValidateIssuer = true,
                        ValidateAudience = true,
                        ValidateLifetime = true,
                        ValidateIssuerSigningKey = true,
                        ValidIssuer = jwtIssuer,
                        ValidAudience = jwtAudience,
                        IssuerSigningKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(jwtKey))
                    };
                });
        }
    }

    #endregion


    #region Middlewares

    public static class MiddleWareConfiguration
    {
        public static void ConfigureMiddleWares(this WebApplication app)
        {
            app.UseRateLimiter();

            app.UseAuthentication();
            app.UseAuthorization();

            // Proxy middleware — intercepte toutes les requêtes et les redirige vers le bon service
            app.UseMiddleware<ReverseProxyMiddleware>();
        }
    }

    #endregion
}
