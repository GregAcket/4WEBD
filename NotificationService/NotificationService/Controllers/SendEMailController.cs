using Microsoft.AspNetCore.Mvc;
using Models.Dtos;
using Services.Interfaces;

namespace NotificationService.Controllers
{
    [Route("api/[controller]/[action]")]
    [ApiController]
    public class SendEMailController(IEmailService emailService) : ControllerBase
    {


        [HttpPost]
        public async Task<IActionResult> SendConfirmationTicketPurchase(TicketConfirmationDto ticketConfirmationDto)
        {
            await emailService.SendTicketConfirmationAsync(ticketConfirmationDto);
            return Ok();
        }
    }
}
