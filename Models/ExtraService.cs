namespace OtelRezervasyonAPI.Models;
public class ExtraService
{
    public int Id { get; private set; }
    public string Name { get; set; } = "";
    public int HotelId { get; set; }
    public decimal Price { get; set; }
    private ExtraService() { }
    public Hotel Hotel { get; set; } = null!;
    public List<StayService> StayServices { get; set; } = new();
}