namespace Models.DTOs.AuthDtos;

public class TokenResponseDto
{
    public string AccessToken { get; set; } = string.Empty;
    public string SessionUid { get; set; } = string.Empty;
}
