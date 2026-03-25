using System.ComponentModel.DataAnnotations;

namespace Models.Entities;

public class Notification
{
    [Key]
    public Guid Uid { get; set; } = Guid.NewGuid();

    [Required]
    public Guid OrderId { get; set; }

    [Required]
    [MaxLength(100)]
    public string RecipientEmail { get; set; } = string.Empty;

    [Required]
    [MaxLength(200)]
    public string EventName { get; set; } = string.Empty;

    [Required]
    [MaxLength(100)]
    public string TicketToken { get; set; } = string.Empty;

    public bool Success { get; set; } = false;

    public string? ErrorMessage { get; set; } = null;

    public DateTime SentAt { get; set; } = DateTime.UtcNow;
}
