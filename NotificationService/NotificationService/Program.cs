using NotificationService;
using NotificationService.Workers;
using DotNetEnv;
using Data;
using Microsoft.EntityFrameworkCore;
using Services.Interfaces;
using Services.Services;
using Models.Settings;
using System.Globalization;
using Repositories.Interfaces;
using Repositories.Repositories;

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

// Lancement de l'application
await app.RunAsync();

#endregion

namespace NotificationService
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
            // EF DbContext
            var dbConnection = Environment.GetEnvironmentVariable("NOTIFICATION_DB")
                ?? throw new InvalidOperationException("NOTIFICATION_DB environment variable is not set.");

            builder.Services.AddDbContext<NotificationContext>(o =>
            {
                o.UseSqlServer(dbConnection,
                    sqlOptions => sqlOptions.MigrationsAssembly("Data"));
            });

            // Services Applicatif
            builder.AddAppSettingsServices();
            builder.AddServices();
            builder.AddRepositories();
        }


        public static void AddServices(this WebApplicationBuilder builder)
        {
            builder.Services.AddScoped<IEmailService, EmailService>();
            builder.Services.AddHostedService<RabbitMqConsumerWorker>();
        }

        public static void AddRepositories(this WebApplicationBuilder builder)
        {
            builder.Services.AddScoped<INotificationRepository, NotificationRepository>();
        }

        public static void AddAppSettingsServices(this WebApplicationBuilder builder)
        {
            var smtpSettings = new SmtpSettings();
            builder.Configuration.GetSection("Smtp").Bind(smtpSettings);
            builder.Services.AddSingleton(smtpSettings);
        }

    }

    #endregion

    #region Migrations

    public static class MigrationExtensions
    {
        public static async Task ApplyMigrationsAsync(this WebApplication app)
        {
            using var scope = app.Services.CreateScope();
            var notificationContext = scope.ServiceProvider.GetRequiredService<NotificationContext>();
            await notificationContext.Database.MigrateAsync();
        }
    }

    #endregion

}
