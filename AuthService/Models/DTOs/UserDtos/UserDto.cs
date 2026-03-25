namespace Models.DTOs.UserDtos;

public class UserDto
{
    public Guid Uid { get; set; }
    public string Email { get; set; } = string.Empty;
    public string Role { get; set; } = string.Empty;
    public DateTime CreationDate { get; set; }
}
