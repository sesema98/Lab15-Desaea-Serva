using Microsoft.EntityFrameworkCore;
using ObservatoriosApi.Entidades;

namespace ObservatoriosApi.Datos;

public partial class ObservatoriosContext(DbContextOptions<ObservatoriosContext> options) : DbContext(options)
{
    public virtual DbSet<Observatorio> Observatorios { get; set; }
    public virtual DbSet<ReservaObservacion> ReservasObservacion { get; set; }
    public virtual DbSet<Usuario> Usuarios { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Usuario>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.HasIndex(e => e.Correo).IsUnique();
            entity.Property(e => e.Correo).HasMaxLength(150).IsRequired();
            entity.Property(e => e.ClaveHash).HasMaxLength(100).IsRequired();
            entity.Property(e => e.Rol).HasMaxLength(30).IsRequired();
        });
        modelBuilder.Entity<Observatorio>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.HasIndex(e => e.Nombre).IsUnique();
            entity.Property(e => e.Nombre).HasMaxLength(120);
            entity.Property(e => e.Ciudad).HasMaxLength(80);
        });
        modelBuilder.Entity<ReservaObservacion>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Visitante).HasMaxLength(100);
            entity.Property(e => e.Correo).HasMaxLength(150);
            entity.Property(e => e.Estado).HasMaxLength(20);
            if (Database.IsNpgsql())
                entity.Property(e => e.FechaHora).HasColumnType("timestamp without time zone");
            entity.HasOne(e => e.Observatorio).WithMany(o => o.ReservasObservacion)
                .HasForeignKey(e => e.ObservatorioId).OnDelete(DeleteBehavior.Restrict);
        });
        OnModelCreatingPartial(modelBuilder);
    }
    partial void OnModelCreatingPartial(ModelBuilder modelBuilder);
}
