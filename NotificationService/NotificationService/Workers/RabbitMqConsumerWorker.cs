using System.Text;
using System.Text.Json;
using Models.Dtos;
using RabbitMQ.Client;
using RabbitMQ.Client.Events;
using Services.Interfaces;

namespace NotificationService.Workers;

public class RabbitMqConsumerWorker(
    IServiceProvider serviceProvider,
    ILogger<RabbitMqConsumerWorker> logger) : BackgroundService
{
    public const string QueueName = "ticket.notification";

    private IConnection? _connection;
    private IModel? _channel;

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        await ConnectWithRetryAsync(stoppingToken);

        // Maintenir le worker vivant jusqu'à l'arrêt de l'application
        await Task.Delay(Timeout.Infinite, stoppingToken).ContinueWith(_ => { }, CancellationToken.None);
    }

    private async Task ConnectWithRetryAsync(CancellationToken stoppingToken)
    {
        while (!stoppingToken.IsCancellationRequested)
        {
            try
            {
                var factory = new ConnectionFactory
                {
                    HostName = Environment.GetEnvironmentVariable("RABBITMQ_HOST")
                        ?? throw new InvalidOperationException("RABBITMQ_HOST environment variable is not set."),
                    UserName = Environment.GetEnvironmentVariable("RABBITMQ_USER")
                        ?? throw new InvalidOperationException("RABBITMQ_USER environment variable is not set."),
                    Password = Environment.GetEnvironmentVariable("RABBITMQ_PASSWORD")
                        ?? throw new InvalidOperationException("RABBITMQ_PASSWORD environment variable is not set."),
                    DispatchConsumersAsync = true
                };

                _connection = factory.CreateConnection();
                _channel = _connection.CreateModel();

                _channel.QueueDeclare(
                    queue: QueueName,
                    durable: true,
                    exclusive: false,
                    autoDelete: false,
                    arguments: null);

                // Un seul message à la fois — ne pas saturer si l'envoi d'email est lent
                _channel.BasicQos(prefetchSize: 0, prefetchCount: 1, global: false);

                var consumer = new AsyncEventingBasicConsumer(_channel);
                consumer.Received += OnMessageReceivedAsync;

                _channel.BasicConsume(queue: QueueName, autoAck: false, consumer: consumer);

                logger.LogInformation("RabbitMQ consumer démarré sur la queue : {Queue}", QueueName);
                return;
            }
            catch (Exception ex)
            {
                logger.LogWarning(ex, "Impossible de se connecter à RabbitMQ. Nouvelle tentative dans 5 secondes...");
                await Task.Delay(TimeSpan.FromSeconds(5), stoppingToken);
            }
        }
    }

    private async Task OnMessageReceivedAsync(object sender, BasicDeliverEventArgs args)
    {
        var json = Encoding.UTF8.GetString(args.Body.ToArray());

        try
        {
            var dto = JsonSerializer.Deserialize<TicketConfirmationDto>(json, new JsonSerializerOptions
            {
                PropertyNameCaseInsensitive = true
            });

            if (dto is null)
            {
                logger.LogWarning("Message RabbitMQ désérialisé en null, rejeté sans requeue.");
                _channel?.BasicNack(args.DeliveryTag, multiple: false, requeue: false);
                return;
            }

            // IEmailService est Scoped — on crée un scope pour l'injecter proprement
            using var scope = serviceProvider.CreateScope();
            var emailService = scope.ServiceProvider.GetRequiredService<IEmailService>();
            await emailService.SendTicketConfirmationAsync(dto);

            _channel?.BasicAck(args.DeliveryTag, multiple: false);
            logger.LogInformation("Email de confirmation envoyé pour la commande {OrderId}", dto.OrderId);
        }
        catch (JsonException ex)
        {
            logger.LogError(ex, "Erreur de désérialisation du message RabbitMQ. Rejeté sans requeue.");
            _channel?.BasicNack(args.DeliveryTag, multiple: false, requeue: false);
        }
        catch (ArgumentException ex)
        {
            logger.LogError(ex, "Données invalides dans le message RabbitMQ. Rejeté sans requeue.");
            _channel?.BasicNack(args.DeliveryTag, multiple: false, requeue: false);
        }
        catch (Exception ex)
        {
            logger.LogError(ex, "Erreur lors du traitement du message pour la commande. Remis en queue.");
            _channel?.BasicNack(args.DeliveryTag, multiple: false, requeue: true);
        }
    }

    public override void Dispose()
    {
        _channel?.Close();
        _connection?.Close();
        base.Dispose();
    }
}
