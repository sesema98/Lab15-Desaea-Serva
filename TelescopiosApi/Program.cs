using System.Text;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.IdentityModel.Tokens;
var builder = WebApplication.CreateBuilder(args);
var clave = builder.Configuration["Jwt:Clave"] ?? "";
var emisor = builder.Configuration["Jwt:Emisor"];
var audiencia = builder.Configuration["Jwt:Audiencia"];
if (clave.Length < 32 || string.IsNullOrWhiteSpace(emisor) || string.IsNullOrWhiteSpace(audiencia))
    throw new InvalidOperationException("Configura Jwt__Clave (mínimo 32 caracteres), Jwt__Emisor y Jwt__Audiencia.");
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme).AddJwtBearer("Bearer", options =>
{
    options.MapInboundClaims = false;
    options.TokenValidationParameters = new TokenValidationParameters
    {
        ValidateIssuer = true, ValidIssuer = emisor,
        ValidateAudience = true, ValidAudience = audiencia,
        ValidateLifetime = true, RequireExpirationTime = true,
        ValidateIssuerSigningKey = true,
        IssuerSigningKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(clave)),
        ValidAlgorithms = [SecurityAlgorithms.HmacSha256],
        RoleClaimType = "role", NameClaimType = "email", ClockSkew = TimeSpan.Zero
    };
});
builder.Services.AddAuthorization();
var app = builder.Build();
app.UseAuthentication();
app.UseAuthorization();
var telescopios = new[]
{
    new Telescopio(1, "Andino 200", "Reflector", 200, "Huaraz"),
    new Telescopio(2, "Sur 150", "Refractor", 150, "Arequipa"),
    new Telescopio(3, "Amazónico 130", "Reflector", 130, "Tarapoto")
};
var grupo = app.MapGroup("/api/telescopios").RequireAuthorization();
grupo.MapGet("", () => Results.Ok(telescopios));
grupo.MapGet("/{id:int}", (int id) => telescopios.FirstOrDefault(t => t.Id == id) is { } t
    ? Results.Ok(t) : Results.NotFound());
app.Run();
record Telescopio(int Id, string Nombre, string Tipo, int AperturaMilimetros, string Ciudad);
