using OtelRezervasyonAPI.Models;

namespace OtelRezervasyonAPI.Repositories.Interfaces;

public interface IKullaniciRepository
{
    Task<kullanici?> KullaniciAdIleGetirAsync(string kullaniciAd);
    Task<kullanici?> IdIleGetirAsync(int kulId);
    Task<kullanici> KullaniciEkleAsync(kullanici kullanici);
}
