using Microsoft.EntityFrameworkCore;
using ObservatoriosApi.Entidades;

namespace ObservatoriosApi.Datos.Repositorios;

public class UsuarioRepositorio(ObservatoriosContext context) : IUsuarioRepositorio
{
    public Task<Usuario?> ObtenerPorCorreoAsync(string correo) =>
        context.Usuarios.FirstOrDefaultAsync(u => u.Correo == correo);
    public async Task AgregarAsync(Usuario usuario) => await context.Usuarios.AddAsync(usuario);
    public Task GuardarAsync() => context.SaveChangesAsync();
}
