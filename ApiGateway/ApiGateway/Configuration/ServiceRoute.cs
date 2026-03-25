namespace ApiGateway.Configuration;

public class ServiceRoute
{
    public string Path { get; set; } = string.Empty;
    public string TargetUrl { get; set; } = string.Empty;
    public bool RequiresAuth { get; set; } = false;
}
