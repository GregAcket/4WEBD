using System.ComponentModel.DataAnnotations;

namespace Models.Entities;

public class User
{
    [Key]
    public Guid Uid { get; set; } = Guid.NewGuid();

    [Required]
    [MaxLength(50)]
    public string Email { get; set; } = string.Empty;

    [MaxLength(50)]
    public string? FirstName { get; set; } = null;

    [MaxLength(50)]
    public string? LastName { get; set; } = null;

    [MaxLength(50)]
    public string? StripeUid { get; set; } = null;

    public UserRole Role { get; set; } = UserRole.User;

    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public DateTime? UpdatedAt { get; set; } = null;
}
