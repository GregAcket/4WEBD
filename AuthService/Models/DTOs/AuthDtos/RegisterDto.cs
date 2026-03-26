using System.ComponentModel.DataAnnotations;

namespace Models.DTOs.AuthDtos;

public class RegisterDto
{
    [Required]
    [MaxLength(50)]
    [RegularExpression(
        @"^[a-zA-Z0-9.é_ñèç%+\-]+@[a-zA-Z0-9ñ.\-]+\.[a-zA-Zñ]{2,}$",
        ErrorMessage = "The Email field is not a valid e-mail address."
    )]
    public string Email { get; set; } = string.Empty;

    [Required]
    [RegularExpression(
        @"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z\d]).{12,}$",
        ErrorMessage = "The password must contain a minimum of 12 characters, including one lowercase, one uppercase, one digit and one special character."
    )]
    public string Password { get; set; } = string.Empty;

    [MaxLength(50)]
    public string? FirstName { get; set; } = null;

    [MaxLength(50)]
    public string? LastName { get; set; } = null;

}
