using System.ComponentModel.DataAnnotations;

namespace Models.DTOs;

public class CreateUserDto
{
    [Required]
    public Guid Uid { get; set; } = Guid.Empty;

    public string? FirstName { get; set; } = null;

    [MaxLength(50)]
    public string? LastName { get; set; } = null;

    [Required]
    [MaxLength(50)]
    [RegularExpression(
        @"^[a-zA-Z0-9.é_ñèç%+\-]+@[a-zA-Z0-9ñ.\-]+\.[a-zA-Zñ]{2,}$",
        ErrorMessage = "The Email field is not a valid e-mail address."
    )]
    public string Email { get; set; } = string.Empty;

    /// <summary>Role: User | Operator | Admin. Defaults to User.</summary>
    public string Role { get; set; } = "User";
}
