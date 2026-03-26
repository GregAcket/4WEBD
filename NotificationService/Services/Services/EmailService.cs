using System.Net;
using System.Net.Mail;
using Models.Dtos;
using Models.Exceptions;
using Models.Settings;
using Services.Interfaces;

namespace Services.Services;

public class EmailService(SmtpSettings smtpSettings) : IEmailService
{
    public async Task SendTicketConfirmationAsync(TicketConfirmationDto confirmation)
    {
        if (!confirmation.Success)
        {
            await SendPaymentRejectedAsync(confirmation);
            return;
        }

        var subject = $"Confirmation d'achat – {confirmation.EventName}";
        var totalPrice = (confirmation.UnitPrice * confirmation.Quantity).ToString("C");
        var unitPriceFormatted = confirmation.UnitPrice.ToString("C");
        var eventDateFormatted = confirmation.EventDate.ToString("dddd dd MMMM yyyy 'à' HH'h'mm");

        var body = $@"<!DOCTYPE html>
<html lang=""fr"">
<head>
    <meta charset=""UTF-8"">
    <meta name=""viewport"" content=""width=device-width, initial-scale=1.0"">
    <title>Confirmation d'achat</title>
</head>
<body style=""margin:0; padding:0; background-color:#f4f4f5; font-family: Arial, Helvetica, sans-serif;"">
    <table width=""100%"" cellpadding=""0"" cellspacing=""0"" style=""background-color:#f4f4f5; padding: 40px 0;"">
        <tr>
            <td align=""center"">
                <table width=""600"" cellpadding=""0"" cellspacing=""0"" style=""background-color:#ffffff; border-radius:8px; overflow:hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.08);"">

                    <!-- Header -->
                    <tr>
                        <td style=""background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%); padding: 32px 40px; text-align:center;"">
                            <h1 style=""margin:0; color:#ffffff; font-size:26px; letter-spacing:1px;"">Booking Tickets</h1>
                            <p style=""margin:8px 0 0; color:#bfdbfe; font-size:14px;"">Votre billet est confirmé !</p>
                        </td>
                    </tr>

                    <!-- Greeting -->
                    <tr>
                        <td style=""padding: 32px 40px 0;"">
                            <p style=""margin:0; font-size:16px; color:#111827;"">Bonjour <strong>{confirmation.BuyerName}</strong>,</p>
                            <p style=""margin:12px 0 0; font-size:15px; color:#374151; line-height:1.6;"">
                                Votre achat a bien été enregistré. Retrouvez ci-dessous le récapitulatif de votre commande.
                            </p>
                        </td>
                    </tr>

                    <!-- Event card -->
                    <tr>
                        <td style=""padding: 24px 40px;"">
                            <table width=""100%"" cellpadding=""0"" cellspacing=""0"" style=""background-color:#eff6ff; border-left:4px solid #2563eb; border-radius:4px;"">
                                <tr>
                                    <td style=""padding: 20px 24px;"">
                                        <p style=""margin:0 0 4px; font-size:11px; text-transform:uppercase; letter-spacing:1px; color:#6b7280;"">Événement</p>
                                        <p style=""margin:0 0 8px; font-size:20px; font-weight:bold; color:#1e3a5f;"">{confirmation.EventName}</p>
                                        {(string.IsNullOrWhiteSpace(confirmation.EventDescription) ? "" : $"<p style=\"margin:0 0 12px; font-size:13px; color:#4b5563; line-height:1.5;\">{confirmation.EventDescription}</p>")}

                                        <table width=""100%"" cellpadding=""0"" cellspacing=""0"">
                                            <tr>
                                                <td width=""50%"" style=""padding-bottom:10px;"">
                                                    <p style=""margin:0; font-size:11px; text-transform:uppercase; color:#9ca3af; letter-spacing:0.5px;"">Date</p>
                                                    <p style=""margin:4px 0 0; font-size:14px; color:#111827; font-weight:600;"">{eventDateFormatted}</p>
                                                </td>
                                                <td width=""50%"" style=""padding-bottom:10px;"">
                                                    <p style=""margin:0; font-size:11px; text-transform:uppercase; color:#9ca3af; letter-spacing:0.5px;"">Lieu</p>
                                                    <p style=""margin:4px 0 0; font-size:14px; color:#111827; font-weight:600;"">{confirmation.Place}</p>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- Order summary -->
                    <tr>
                        <td style=""padding: 0 40px 24px;"">
                            <p style=""margin:0 0 12px; font-size:13px; text-transform:uppercase; letter-spacing:1px; color:#6b7280;"">Récapitulatif de commande</p>
                            <table width=""100%"" cellpadding=""0"" cellspacing=""0"" style=""border:1px solid #e5e7eb; border-radius:6px; overflow:hidden;"">
                                <thead>
                                    <tr style=""background-color:#f9fafb;"">
                                        <th style=""padding:10px 16px; text-align:left; font-size:12px; color:#6b7280; font-weight:600; border-bottom:1px solid #e5e7eb;"">Type de billet</th>
                                        <th style=""padding:10px 16px; text-align:center; font-size:12px; color:#6b7280; font-weight:600; border-bottom:1px solid #e5e7eb;"">Qté</th>
                                        <th style=""padding:10px 16px; text-align:right; font-size:12px; color:#6b7280; font-weight:600; border-bottom:1px solid #e5e7eb;"">Prix unitaire</th>
                                        <th style=""padding:10px 16px; text-align:right; font-size:12px; color:#6b7280; font-weight:600; border-bottom:1px solid #e5e7eb;"">Total</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <tr>
                                        <td style=""padding:12px 16px; font-size:14px; color:#111827;"">{confirmation.TicketType}</td>
                                        <td style=""padding:12px 16px; font-size:14px; color:#111827; text-align:center;"">{confirmation.Quantity}</td>
                                        <td style=""padding:12px 16px; font-size:14px; color:#111827; text-align:right;"">{unitPriceFormatted}</td>
                                        <td style=""padding:12px 16px; font-size:14px; color:#111827; text-align:right;"">{totalPrice}</td>
                                    </tr>
                                </tbody>
                                <tfoot>
                                    <tr style=""background-color:#f9fafb; border-top:2px solid #e5e7eb;"">
                                        <td colspan=""3"" style=""padding:12px 16px; font-size:14px; font-weight:700; color:#111827; text-align:right;"">Total payé</td>
                                        <td style=""padding:12px 16px; font-size:16px; font-weight:700; color:#2563eb; text-align:right;"">{totalPrice}</td>
                                    </tr>
                                </tfoot>
                            </table>
                        </td>
                    </tr>

                    <!-- Ticket token -->
                    <tr>
                        <td style=""padding: 0 40px 32px;"">
                            <table width=""100%"" cellpadding=""0"" cellspacing=""0"" style=""background-color:#f0fdf4; border:1px dashed #86efac; border-radius:6px;"">
                                <tr>
                                    <td style=""padding:20px 24px; text-align:center;"">
                                        <p style=""margin:0 0 8px; font-size:12px; text-transform:uppercase; letter-spacing:1px; color:#16a34a; font-weight:600;"">Votre code d'accès</p>
                                        <p style=""margin:0; font-size:22px; font-weight:bold; color:#166534; letter-spacing:4px; font-family: 'Courier New', monospace;"">{confirmation.TicketToken}</p>
                                        <p style=""margin:10px 0 0; font-size:12px; color:#4b5563;"">Présentez ce code à l'entrée de l'événement.</p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- Order reference -->
                    <tr>
                        <td style=""padding: 0 40px 32px; text-align:center;"">
                            <p style=""margin:0; font-size:12px; color:#9ca3af;"">Référence de commande : <strong style=""color:#6b7280;"">{confirmation.OrderId}</strong></p>
                        </td>
                    </tr>

                    <!-- Footer -->
                    <tr>
                        <td style=""background-color:#f9fafb; border-top:1px solid #e5e7eb; padding:24px 40px; text-align:center;"">
                            <p style=""margin:0; font-size:12px; color:#9ca3af; line-height:1.8;"">
                                Cet email a été envoyé automatiquement, merci de ne pas y répondre.<br>
                                En cas de problème, contactez notre support.<br>
                                <span style=""color:#d1d5db;"">© {DateTime.UtcNow.Year} Booking Tickets – Tous droits réservés</span>
                            </p>
                        </td>
                    </tr>

                </table>
            </td>
        </tr>
    </table>
</body>
</html>";

        using var smtpClient = new SmtpClient(smtpSettings.Host, smtpSettings.Port)
        {
            Credentials = new NetworkCredential(smtpSettings.Email, smtpSettings.Password),
            EnableSsl = true
        };

        var mailMessage = new MailMessage
        {
            From = new MailAddress(smtpSettings.Email, "Booking Tickets"),
            Subject = subject,
            Body = body,
            IsBodyHtml = true
        };
        mailMessage.To.Add(confirmation.BuyerEmail);

        try
        {
            await smtpClient.SendMailAsync(mailMessage);
        }
        catch (Exception ex)
        {
            throw new EmailSendException($"Failed to send confirmation email for order {confirmation.OrderId}: {ex.Message}", ex);
        }
    }

    private async Task SendPaymentRejectedAsync(TicketConfirmationDto confirmation)
    {
        var subject = $"Échec du paiement – {confirmation.EventName}";

        var body = $@"<!DOCTYPE html>
<html lang=""fr"">
<head>
    <meta charset=""UTF-8"">
    <meta name=""viewport"" content=""width=device-width, initial-scale=1.0"">
    <title>Échec du paiement</title>
</head>
<body style=""margin:0; padding:0; background-color:#f4f4f5; font-family: Arial, Helvetica, sans-serif;"">
    <table width=""100%"" cellpadding=""0"" cellspacing=""0"" style=""background-color:#f4f4f5; padding: 40px 0;"">
        <tr>
            <td align=""center"">
                <table width=""600"" cellpadding=""0"" cellspacing=""0"" style=""background-color:#ffffff; border-radius:8px; overflow:hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.08);"">

                    <!-- Header -->
                    <tr>
                        <td style=""background: linear-gradient(135deg, #7f1d1d 0%, #dc2626 100%); padding: 32px 40px; text-align:center;"">
                            <h1 style=""margin:0; color:#ffffff; font-size:26px; letter-spacing:1px;"">Booking Tickets</h1>
                            <p style=""margin:8px 0 0; color:#fecaca; font-size:14px;"">Votre paiement n'a pas pu être traité.</p>
                        </td>
                    </tr>

                    <!-- Greeting -->
                    <tr>
                        <td style=""padding: 32px 40px 0;"">
                            <p style=""margin:0; font-size:16px; color:#111827;"">Bonjour <strong>{confirmation.BuyerName}</strong>,</p>
                            <p style=""margin:12px 0 0; font-size:15px; color:#374151; line-height:1.6;"">
                                Nous n'avons pas pu finaliser votre achat pour l'événement <strong>{confirmation.EventName}</strong>
                                {(string.IsNullOrWhiteSpace(confirmation.EventDescription) ? "" : $"<em style=\"color:#6b7280;\">– {confirmation.EventDescription}</em>")}.<br>
                                Votre carte bancaire n'a pas été débitée.
                            </p>
                        </td>
                    </tr>

                    <!-- Event info -->
                    <tr>
                        <td style=""padding: 24px 40px 0;"">
                            <table width=""100%"" cellpadding=""0"" cellspacing=""0"" style=""background-color:#fef2f2; border-left:4px solid #dc2626; border-radius:4px;"">
                                <tr>
                                    <td style=""padding: 20px 24px;"">
                                        <table width=""100%"" cellpadding=""0"" cellspacing=""0"">
                                            <tr>
                                                <td width=""50%"" style=""padding-bottom:10px;"">
                                                    <p style=""margin:0; font-size:11px; text-transform:uppercase; color:#9ca3af; letter-spacing:0.5px;"">Date</p>
                                                    <p style=""margin:4px 0 0; font-size:14px; color:#7f1d1d; font-weight:600;"">{confirmation.EventDate.ToString("dddd dd MMMM yyyy 'à' HH'h'mm")}</p>
                                                </td>
                                                <td width=""50%"" style=""padding-bottom:10px;"">
                                                    <p style=""margin:0; font-size:11px; text-transform:uppercase; color:#9ca3af; letter-spacing:0.5px;"">Lieu</p>
                                                    <p style=""margin:4px 0 0; font-size:14px; color:#7f1d1d; font-weight:600;"">{confirmation.Place}</p>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- Error detail -->
                    <tr>
                        <td style=""padding: 16px 40px;"">
                            <table width=""100%"" cellpadding=""0"" cellspacing=""0"" style=""background-color:#fef2f2; border-left:4px solid #dc2626; border-radius:4px;"">
                                <tr>
                                    <td style=""padding: 20px 24px;"">
                                        <p style=""margin:0 0 8px; font-size:11px; text-transform:uppercase; letter-spacing:1px; color:#9ca3af;"">Motif du rejet</p>
                                        <p style=""margin:0; font-size:15px; color:#7f1d1d; font-weight:600;"">{confirmation.ErrorMessage ?? "Paiement refusé par l'émetteur de la carte."}</p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- Order reference -->
                    <tr>
                        <td style=""padding: 0 40px 32px; text-align:center;"">
                            <p style=""margin:0; font-size:12px; color:#9ca3af;"">Référence de commande : <strong style=""color:#6b7280;"">{confirmation.OrderId}</strong></p>
                        </td>
                    </tr>

                    <!-- CTA -->
                    <tr>
                        <td style=""padding: 0 40px 32px; text-align:center;"">
                            <p style=""margin:0; font-size:14px; color:#374151;"">
                                Vous pouvez réessayer votre achat en vérifiant les informations de votre carte.<br>
                                Si le problème persiste, contactez votre banque ou notre support.
                            </p>
                        </td>
                    </tr>

                    <!-- Footer -->
                    <tr>
                        <td style=""background-color:#f9fafb; border-top:1px solid #e5e7eb; padding:24px 40px; text-align:center;"">
                            <p style=""margin:0; font-size:12px; color:#9ca3af; line-height:1.8;"">
                                Cet email a été envoyé automatiquement, merci de ne pas y répondre.<br>
                                <span style=""color:#d1d5db;"">© {DateTime.UtcNow.Year} Booking Tickets – Tous droits réservés</span>
                            </p>
                        </td>
                    </tr>

                </table>
            </td>
        </tr>
    </table>
</body>
</html>";

        using var smtpClient = new SmtpClient(smtpSettings.Host, smtpSettings.Port)
        {
            Credentials = new NetworkCredential(smtpSettings.Email, smtpSettings.Password),
            EnableSsl = true
        };

        var mailMessage = new MailMessage
        {
            From = new MailAddress(smtpSettings.Email, "Booking Tickets"),
            Subject = subject,
            Body = body,
            IsBodyHtml = true
        };
        mailMessage.To.Add(confirmation.BuyerEmail);

        try
        {
            await smtpClient.SendMailAsync(mailMessage);
        }
        catch (Exception ex)
        {
            throw new EmailSendException($"Failed to send payment rejection email for order {confirmation.OrderId}: {ex.Message}", ex);
        }
    }
}
