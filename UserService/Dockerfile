FROM mcr.microsoft.com/dotnet/sdk:9.0 AS build
WORKDIR /src

COPY Models/Models.csproj Models/
COPY Data/Data.csproj Data/
COPY Repositories/Repositories.csproj Repositories/
COPY Services/Services.csproj Services/
COPY UserService/UserService.csproj UserService/
RUN dotnet restore UserService/UserService.csproj

COPY . .
RUN dotnet publish UserService/UserService.csproj -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:9.0
WORKDIR /app
COPY --from=build /app/publish .
ENTRYPOINT ["dotnet", "UserService.dll"]
