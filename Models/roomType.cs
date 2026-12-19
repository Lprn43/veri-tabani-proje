namespace OtelRezervasyonAPI.Models;
public class RoomType
{
    public int Id { get; private set; }
    public string Name { get; set; } = "";
    public int Capacity { get; set; }
    public string? Description { get; set; }
    public decimal BasePrice { get; set; }
    public int HotelId { get; set; }
    private RoomType() { }
    public Hotel Hotel { get; set; } = null!;
    public List<Room> Rooms { get; set; } = new();
    public List<SeasonalPrice> SeasonalPrices { get; set; } = new();
}
