namespace ApiGateway.Configuration;

public static class ConfigRoute
{
    public static List<ServiceRoute> GetRoutes() =>
    [
        new() { Path = "/api/auth",   TargetUrl = "http://auth-service:8080",         RequiresAuth = false },
        new() { Path = "/api/users",  TargetUrl = "http://user-service:8080",         RequiresAuth = true  },
        new() { Path = "/api/events", TargetUrl = "http://event-service:8080",        RequiresAuth = false },
        new() { Path = "/api/tickets",TargetUrl = "http://payment-service:8080",      RequiresAuth = true  },
    ];
}