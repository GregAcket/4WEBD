using System.ComponentModel.DataAnnotations;

namespace Models.Entities;

public class RefreshTokenSession
{
    [Key]
    public Guid SessionUid { get; set; } = Guid.NewGuid();

    [Required]
    public Guid UserUid { get; set; } = Guid.Empty;

    [Required]
    public string RefreshToken { get; set; } = string.Empty;

    public string? DeviceInfo { get; set; } = null;

    public string? IpAddress { get; set; } = null;

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    [Required]
    public DateTime LastUsedAt { get; set; } = DateTime.UtcNow;

    [Required]
    public DateTime ExpiresAt { get; set; } = DateTime.UtcNow.AddDays(1);

    public bool IsRevoked { get; set; } = false;
}
