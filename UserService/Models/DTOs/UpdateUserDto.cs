using System.ComponentModel.DataAnnotations;

namespace Models.DTOs;

public class UpdateUserDto
{
    [MaxLength(50)]
    public string? FirstName { get; set; } = null;

    [MaxLength(50)]
    public string? LastName { get; set; } = null;

    [MaxLength(50)]
    public string? StripeUid { get; set; } = null;
}
