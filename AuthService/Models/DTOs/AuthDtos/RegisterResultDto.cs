namespace Models.DTOs.AuthDtos;

public class RegisterResultDto
{
    public bool Success { get; set; } = false;
    public string? Error { get; set; } = null;
}
