using System.ComponentModel.DataAnnotations;

namespace Models.DTOs;

public class ChangeRoleDto
{
    [Required]
    public string Role { get; set; } = string.Empty;
}
