namespace ApiGateway.Configuration;

public static class ConfigRoute
{
    public static List<ServiceRoute> GetRoutes() =>
    [
        new() { Path = "/api/auth",   TargetUrl = "http://auth-service:8080",         RequiresAuth = false },
        new() { Path = "/api/users",  TargetUrl = "http://user-service:8080",         RequiresAuth = true  },
        new() { Path = "/events",  TargetUrl = "http://event:8080",   AuthRequiredMethods = ["POST", "PATCH", "DELETE"] },
        new() { Path = "/tickets", TargetUrl = "http://tickets:8080", RequiresAuth = true  },
    ];
}