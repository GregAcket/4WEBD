using Models.Dtos;

namespace Services.Interfaces;

public interface IEmailService
{
    Task SendTicketConfirmationAsync(TicketConfirmationDto confirmation);
}
