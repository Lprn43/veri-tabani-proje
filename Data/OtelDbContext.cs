using Microsoft.EntityFrameworkCore;
using OtelRezervasyonAPI.Data;
using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Data;

public class OtelDbContext : DbContext
{
    public OtelDbContext(DbContextOptions<OtelDbContext> options) : base(options) { }

    public DbSet<ekHizmet> ekHizmet => Set<ekHizmet>();
    public DbSet<islemLog> islemLog => Set<islemLog>();
    public DbSet<Konaklama> Konaklama => Set<Konaklama>();
    public DbSet<KonaklamaHizmeti> konaklamaHizmeti => Set<KonaklamaHizmeti>();
    public DbSet<kullanici> kullanici => Set<kullanici>();
    public DbSet<Misafir> Misafir => Set<Misafir>();
    public DbSet<oda> oda => Set<oda>();
    public DbSet<odaTipi> odaTipi => Set<odaTipi>();
    public DbSet<Odeme> Odeme => Set<Odeme>();
    public DbSet<Otel> Otel => Set<Otel>();
    public DbSet<Personel> Personel => Set<Personel>();
    public DbSet<Rezervasyon> Rezervasyon => Set<Rezervasyon>();
    public DbSet<sezonFiyati> sezonFiyati => Set<sezonFiyati>();
    public DbSet<temizlikKaydi> temizlikKaydi => Set<temizlikKaydi>();
}
