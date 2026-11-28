FROM mcr.microsoft.com/dotnet/sdk:10.0.404@sha256:8c6edfb26c85153f236d26efebd9ad349aec403583f343f201ee67838b23658d AS build
WORKDIR /src

COPY global.json Directory.Build.props Directory.Packages.props Nx809jDriverLab.sln ./
COPY src/Lab.Core/Lab.Core.csproj src/Lab.Core/
COPY src/Lab.Core/packages.lock.json src/Lab.Core/
COPY src/Lab.Persistence/Lab.Persistence.csproj src/Lab.Persistence/
COPY src/Lab.Persistence/packages.lock.json src/Lab.Persistence/
COPY src/Lab.Hub/Lab.Hub.csproj src/Lab.Hub/
COPY src/Lab.Hub/packages.lock.json src/Lab.Hub/
COPY infra/migrations/001_initial.sql infra/migrations/
RUN dotnet restore src/Lab.Hub/Lab.Hub.csproj --locked-mode

COPY . .
RUN dotnet publish src/Lab.Hub/Lab.Hub.csproj --configuration Release --no-restore --output /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:10.0.4@sha256:8b75cdf59a5068d9adfd8a6d202cc7671b2dc8f5f46c51e3b88a0a632e8fad1f AS runtime
WORKDIR /app
RUN mkdir -p /var/lib/nx809j/evidence && chown $APP_UID:$APP_UID /var/lib/nx809j/evidence
COPY --from=build --chown=$APP_UID:$APP_UID /app/publish .
ENV ASPNETCORE_URLS=http://+:8080
EXPOSE 8080
USER $APP_UID
ENTRYPOINT ["dotnet", "Lab.Hub.dll"]
