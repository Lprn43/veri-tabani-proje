namespace OtelRezervasyonAPI.Models;
public class SeasonalPrice
{
    public int Id { get; private set; }
    public int RoomTypeId { get; set; }
    public DateOnly StartDate { get; set; }
    public DateOnly EndDate { get; set; }
    public decimal PricePerNight { get; set; }
    private SeasonalPrice() { }
    public RoomType RoomType { get; set; } = null!;
}