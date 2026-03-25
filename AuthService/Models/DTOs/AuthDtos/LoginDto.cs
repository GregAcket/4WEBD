using System.ComponentModel.DataAnnotations;

namespace Models.DTOs.AuthDtos;

public class LoginDto
{
    [Required]
    [MaxLength(50)]
    [RegularExpression(
        @"^[a-zA-Z0-9.é_ñèç%+\-]+@[a-zA-Z0-9ñ.\-]+\.[a-zA-Zñ]{2,}$",
        ErrorMessage = "The Email field is not a valid e-mail address."
    )]
    public string Email { get; set; } = string.Empty;

    [Required]
    public string Password { get; set; } = string.Empty;
}
