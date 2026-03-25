namespace Models.DTOs;

public class UserDto
{
    public Guid Uid { get; set; } = Guid.Empty;
    public string Email { get; set; } = string.Empty;
    public string? FirstName { get; set; } = null;
    public string? LastName { get; set; } = null;
    public string? StripeUid { get; set; } = null;
    public string Role { get; set; } = string.Empty;
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public DateTime? UpdatedAt { get; set; } = null;
}
