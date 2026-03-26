using System.Globalization;
using System.Reflection;
using System.Text;
using System.Text.Json.Serialization;
using System.Threading.RateLimiting;
using Microsoft.AspNetCore.RateLimiting;
using AuthService;
using Data;
using DotNetEnv;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Tokens;
using Microsoft.OpenApi.Models;
using Repositories.Interfaces;
using Repositories.Repositories;
using Services.Interfaces;
using Services.Services;
using Swashbuckle.AspNetCore.Filters;

#region Main

//Charge les variables d'environnement depuis le fichier .env
Env.Load("../.env");

// Création du builder
var builder = WebApplication.CreateBuilder(args);

// Configuration de l'application
builder.ConfigureApplication();

// Configuration de tous les services
builder.ConfigureServices();

// Génération de l'application
var app = builder.Build();

// Application automatique des migrations
await app.ApplyMigrationsAsync();

// Configuration des middlewares
app.ConfigureMiddleWares();

// Lancement de l'application
await app.RunAsync();

#endregion


namespace AuthService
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

        }
    }

    #endregion

    #region Services

    /// <summary>
    /// Configuration des services de l'application
    /// </summary>
    public static class ServiceConfiguration
    {
        public static void ConfigureServices(this WebApplicationBuilder builder)
        {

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

                options.AddFixedWindowLimiter("Refresh", config =>
                {
                    config.Window = TimeSpan.FromMinutes(1);
                    config.PermitLimit = 20;
                    config.QueueProcessingOrder = QueueProcessingOrder.OldestFirst;
                    config.QueueLimit = 0;
                });
            });

            builder.Services.AddControllers().AddJsonOptions(o => o.JsonSerializerOptions.ReferenceHandler = ReferenceHandler.IgnoreCycles);

            // EF DBContexts

            var dbConnection = Environment.GetEnvironmentVariable("AUTH_DB")
                ?? throw new InvalidOperationException("AUTH_DB environment variable is not set.");

            builder.Services.AddDbContext<AuthContext>(o =>
            {
                o.UseSqlServer(dbConnection,
                   sqlOptions => sqlOptions.MigrationsAssembly("Data"));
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



            // SWAGGER

            builder.Services.AddEndpointsApiExplorer();
            builder.Services.AddSwaggerGen(c =>
            {
                c.SwaggerDoc("v1", new OpenApiInfo { Title = "4CITE", Version = "v1" });
                string xmlFile = $"{Assembly.GetExecutingAssembly().GetName().Name}.xml";
                string xmlPath = Path.Combine(AppContext.BaseDirectory, xmlFile);
                c.IncludeXmlComments(xmlPath);

                c.AddSecurityDefinition("oauth2", new OpenApiSecurityScheme
                {
                    In = ParameterLocation.Header,
                    Name = "Authorization",
                    Type = SecuritySchemeType.ApiKey
                });
                c.OperationFilter<SecurityRequirementsOperationFilter>();
            });

            // Services Applicatif
            builder.AddServices();
            builder.AddRepositories();

        }

        public static void AddServices(this WebApplicationBuilder builder)
        {
            var userServiceUrl = Environment.GetEnvironmentVariable("USER_SERVICE_URL")
                ?? throw new InvalidOperationException("USER_SERVICE_URL environment variable is not set.");
            builder.Services.AddHttpClient("user-service", c =>
            {
                c.BaseAddress = new Uri(userServiceUrl);
            });

            builder.Services.AddScoped<IPasswordService, PasswordService>();
            builder.Services.AddScoped<ITokenService, TokenService>();
            builder.Services.AddScoped<IAuthService, Services.Services.AuthService>();
        }

        public static void AddRepositories(this WebApplicationBuilder builder)
        {
            builder.Services.AddScoped<IUserRepository, UserRepository>();
            builder.Services.AddScoped<IRefreshTokenSessionRepository, RefreshTokenSessionRepository>();
        }


    }

    #endregion

    #region Migrations

    public static class MigrationExtensions
    {
        public static async Task ApplyMigrationsAsync(this WebApplication app)
        {
            using var scope = app.Services.CreateScope();
            var authContext = scope.ServiceProvider.GetRequiredService<AuthContext>();
            await authContext.Database.MigrateAsync();
        }
    }


    #endregion

    #region Middlewares

    public static class MiddleWareConfiguration
    {
        public static void ConfigureMiddleWares(this WebApplication app)
        {
            if (app.Environment.IsDevelopment())
            {
                app.UseSwagger();
                app.UseSwaggerUI();
            }

            app.UseRateLimiter();

            app.UseAuthentication();
            app.UseAuthorization();

            app.MapControllers().RequireRateLimiting("Fixed");
        }
    }

    #endregion

}