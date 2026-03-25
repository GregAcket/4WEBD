using System;
using System.ComponentModel.DataAnnotations;

namespace Models.Entities;

public class User
{
    [Key]
    public Guid Uid { get; set; } = Guid.NewGuid();

    [Required]
    [MaxLength(50)]
    public string Email { get; set; } = string.Empty;

    [Required]
    public byte[] PasswordHash { get; set; } = [];

    [Required]
    public byte[] PasswordSalt { get; set; } = [];

    public UserRole Role { get; set; } = UserRole.User;

    public DateTime CreationDate { get; set; } = DateTime.UtcNow;
}
