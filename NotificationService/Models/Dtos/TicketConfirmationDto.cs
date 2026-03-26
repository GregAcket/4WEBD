namespace Models.Dtos;

public class TicketConfirmationDto
{
    public bool Success { get; set; } = true;
    public string BuyerName { get; set; } = string.Empty;
    public string BuyerEmail { get; set; } = string.Empty;
    public string OrderId { get; set; } = string.Empty;
    public string EventName { get; set; } = string.Empty;
    public string EventDescription { get; set; } = string.Empty;
    public DateTime EventDate { get; set; } = DateTime.UtcNow;
    public string Place { get; set; } = string.Empty;
    public string TicketType { get; set; } = string.Empty;
    public int Quantity { get; set; } = 0;
    public decimal UnitPrice { get; set; } = 0;
    public string TicketToken { get; set; } = string.Empty;
    public string? ErrorMessage { get; set; } = null;
}
