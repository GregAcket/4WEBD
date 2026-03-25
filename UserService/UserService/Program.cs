using System.Globalization;
using System.Reflection;
using System.Text;
using System.Text.Json.Serialization;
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
using UserService;

#region Main

Env.Load("../.env");

var builder = WebApplication.CreateBuilder(args);

builder.ConfigureApplication();
builder.ConfigureServices();

var app = builder.Build();

await app.ApplyMigrationsAsync();

app.ConfigureMiddleWares();

await app.RunAsync();

#endregion


namespace UserService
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

    public static class ServiceConfiguration
    {
        public static void ConfigureServices(this WebApplicationBuilder builder)
        {
            builder.Services.AddAuthorization();

            builder.Services.AddControllers()
                .AddJsonOptions(o => o.JsonSerializerOptions.ReferenceHandler = ReferenceHandler.IgnoreCycles);

            // EF DbContext
            var dbConnection = Environment.GetEnvironmentVariable("USER_DB")
                ?? throw new InvalidOperationException("USER_DB environment variable is not set.");

            builder.Services.AddDbContext<UserContext>(o =>
            {
                o.UseSqlServer(dbConnection,
                    sqlOptions => sqlOptions.MigrationsAssembly("Data"));
            });

            // JWT Bearer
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

            // Swagger
            builder.Services.AddEndpointsApiExplorer();
            builder.Services.AddSwaggerGen(c =>
            {
                c.SwaggerDoc("v1", new OpenApiInfo { Title = "UserService", Version = "v1" });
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

            // Stripe
            Stripe.StripeConfiguration.ApiKey = Environment.GetEnvironmentVariable("STRIPE_SECRET_KEY")
                ?? throw new InvalidOperationException("STRIPE_SECRET_KEY environment variable is not set.");

            // DI
            builder.Services.AddScoped<IUserRepository, UserRepository>();
            builder.Services.AddScoped<IStripeService, Services.Services.StripeService>();
            builder.Services.AddScoped<IUserService, Services.Services.UserService>();
        }
    }

    #endregion

    #region Migrations

    public static class MigrationExtensions
    {
        public static async Task ApplyMigrationsAsync(this WebApplication app)
        {
            using var scope = app.Services.CreateScope();
            var context = scope.ServiceProvider.GetRequiredService<UserContext>();
            await context.Database.MigrateAsync();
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

            app.UseAuthentication();
            app.UseAuthorization();

            app.MapControllers();
        }
    }

    #endregion
}
