namespace ApiGateway.Configuration;

public static class ConfigRoute
{
    public static List<ServiceRoute> GetRoutes() =>
    [
        new() { Path = "/api/auth",  TargetUrl = Env("AUTH_SERVICE_URL"),    RequiresAuth = false },
        new() { Path = "/api/users", TargetUrl = Env("USER_SERVICE_URL"),    RequiresAuth = true  },
        new() { Path = "/events",    TargetUrl = Env("EVENT_SERVICE_URL"),   AuthRequiredMethods = ["POST", "PATCH", "DELETE"] },
        new() { Path = "/tickets",   TargetUrl = Env("TICKETS_SERVICE_URL"), RequiresAuth = true  },
    ];

    private static string Env(string key) =>
        Environment.GetEnvironmentVariable(key)
        ?? throw new InvalidOperationException($"{key} environment variable is not set.");
}