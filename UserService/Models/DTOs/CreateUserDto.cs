using System.ComponentModel.DataAnnotations;

namespace Models.DTOs;

public class CreateUserDto
{
    [Required]
    public Guid Uid { get; set; } = Guid.Empty;

    [Required]
    [MaxLength(50)]
    [RegularExpression(
        @"^[a-zA-Z0-9.é_ñèç%+\-]+@[a-zA-Z0-9ñ.\-]+\.[a-zA-Zñ]{2,}$",
        ErrorMessage = "The Email field is not a valid e-mail address."
    )]
    public string Email { get; set; } = string.Empty;
}
