namespace OtelRezervasyonAPI.Models.DTOs;

public class OdaDurumVeSonTemizlikDto
{
    public int odaNo { get; set; }
    public string durum { get; set; } = "";
    public DateOnly enSonTemizlikTarihi { get; set; }
}

public class BugunGirenCikanDto
{
    public int misafirID { get; set; }
    public string ad { get; set; } = "";
    public string soyad { get; set; } = "";
    public string TCpasaport { get; set; } = "";
    public string telNo { get; set; } = "";
    public string ePosta { get; set; } = "";
    public DateOnly dogumTarihi { get; set; }
    public DateOnly? gercekGirisTarihi { get; set; }
    public DateOnly? gercekCikisTarihi { get; set; }
}

public class KonaklamaTutarDto
{
    public int KonaklamaId { get; set; }
    public int GeceSayisi { get; set; }
    public decimal KonaklamaTutari { get; set; }
    public decimal EkHizmetTutari { get; set; }
    public decimal GenelToplam { get; set; }
}

public class DolulukGelirRaporDto
{
    public decimal DolulukOran { get; set; }
    public int DoluOda { get; set; }
    public int ToplamOda { get; set; }
    public decimal ToplamGelir { get; set; }
}
