using System.ComponentModel.DataAnnotations;

namespace Models.DTOs.UserDtos;

public class ChangeRoleDto
{
    [Required]
    public string Role { get; set; } = string.Empty;
}
