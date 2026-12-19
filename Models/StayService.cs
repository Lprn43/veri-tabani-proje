namespace OtelRezervasyonAPI.Models;
public class StayService
{
    public int Id { get; private set; }
    public int StayId { get; set; }
    public int ExtraServiceId { get; set; }
    public int Quantity { get; set; }
    public DateOnly Date { get; set; }
    private StayService() { }
    public Stay Stay { get; set; } = null!;
    public ExtraService ExtraService { get; set; } = null!;
}