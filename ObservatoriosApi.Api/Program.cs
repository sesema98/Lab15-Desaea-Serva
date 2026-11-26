using Microsoft.EntityFrameworkCore;
using System.Text;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.IdentityModel.Tokens;
using Microsoft.OpenApi;
using ObservatoriosApi.Datos;
using ObservatoriosApi.Datos.Repositorios;
using ObservatoriosApi.Negocio;
using ObservatoriosApi.Negocio.Servicios;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen(options =>
{
    options.AddSecurityDefinition("Bearer", new OpenApiSecurityScheme
    {
        Type = SecuritySchemeType.Http, Scheme = "bearer", BearerFormat = "JWT",
        Description = "Pega solo el token obtenido en POST /api/auth/login."
    });
    options.AddSecurityRequirement(document => new OpenApiSecurityRequirement
    {
        [new OpenApiSecuritySchemeReference("Bearer", document)] = []
    });
});
var jwt = builder.Configuration.GetSection("Jwt").Get<JwtOpciones>() ?? new();
if (jwt.Clave.Length < 32 || Encoding.UTF8.GetByteCount(jwt.Clave) < 32 || jwt.Minutos <= 0 ||
    string.IsNullOrWhiteSpace(jwt.Emisor) || string.IsNullOrWhiteSpace(jwt.Audiencia))
    throw new InvalidOperationException("Configura Jwt:Clave (32 caracteres o más) y Jwt:Minutos en user-secrets o variables de entorno.");
builder.Services.AddSingleton(jwt);
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme).AddJwtBearer(options =>
{
    options.MapInboundClaims = false;
    options.TokenValidationParameters = new TokenValidationParameters
    {
        ValidateIssuer = true, ValidIssuer = jwt.Emisor,
        ValidateAudience = true, ValidAudience = jwt.Audiencia,
        ValidateLifetime = true, RequireExpirationTime = true,
        ValidateIssuerSigningKey = true,
        IssuerSigningKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(jwt.Clave)),
        ValidAlgorithms = [SecurityAlgorithms.HmacSha256],
        RoleClaimType = "role", NameClaimType = "email", ClockSkew = TimeSpan.Zero
    };
});
builder.Services.AddAuthorization();
builder.Services.AddDbContext<ObservatoriosContext>(options =>
{
    if (builder.Configuration.GetValue<bool>("UseInMemoryDatabase"))
        options.UseInMemoryDatabase("ObservatoriosPruebas");
    else if (builder.Configuration["DatabaseProvider"] == "PostgreSQL")
        options.UseNpgsql(builder.Configuration.GetConnectionString("Observatorios"));
    else
        options.UseSqlServer(builder.Configuration.GetConnectionString("Observatorios"));
});
builder.Services.AddScoped<IObservatorioRepositorio, ObservatorioRepositorio>();
builder.Services.AddScoped<IReservaObservacionRepositorio, ReservaObservacionRepositorio>();
builder.Services.AddScoped<IObservatorioServicio, ObservatorioServicio>();
builder.Services.AddScoped<IReservaObservacionServicio, ReservaObservacionServicio>();
builder.Services.AddScoped<IUsuarioRepositorio, UsuarioRepositorio>();
builder.Services.AddScoped<IAuthServicio, AuthServicio>();
builder.Services.AddAutoMapper(cfg => cfg.AddProfile<MappingProfile>());

var app = builder.Build();
if (app.Configuration.GetValue<bool>("UseInMemoryDatabase"))
{
    using var scope = app.Services.CreateScope();
    var db = scope.ServiceProvider.GetRequiredService<ObservatoriosContext>();
    await db.Database.EnsureCreatedAsync();
    if (!await db.Observatorios.AnyAsync())
    {
        db.Observatorios.AddRange(
            new ObservatoriosApi.Entidades.Observatorio { Nombre = "Cielo Andino", Ciudad = "Huaraz", Capacidad = 35, Activo = true },
            new ObservatoriosApi.Entidades.Observatorio { Nombre = "Mirador del Sur", Ciudad = "Arequipa", Capacidad = 25, Activo = true },
            new ObservatoriosApi.Entidades.Observatorio { Nombre = "Horizonte Amazónico", Ciudad = "Tarapoto", Capacidad = 20, Activo = false });
        await db.SaveChangesAsync();
    }
    // Cuentas de demostración locales, solo en la base temporal.
    if (!await db.Usuarios.AnyAsync())
    {
        const string hashDemo = "$2a$11$UqMmb8pRaEdZ8yliO.Z5tO9oxVvHj393PxUCdLlwbC2r2/qEEx02O";
        db.Usuarios.AddRange(
            new ObservatoriosApi.Entidades.Usuario { Correo = "visitante@observatorios.test", ClaveHash = hashDemo, Rol = "Visitante" },
            new ObservatoriosApi.Entidades.Usuario { Correo = "coordinador@observatorios.test", ClaveHash = hashDemo, Rol = "Coordinador" });
        await db.SaveChangesAsync();
    }
}
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}
if (!app.Configuration.GetValue<bool>("DisableHttpsRedirection"))
    app.UseHttpsRedirection();
app.UseAuthentication();
app.UseAuthorization();
app.MapControllers();
app.Run();
