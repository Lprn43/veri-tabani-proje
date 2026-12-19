namespace OtelRezervasyonAPI.Models;
public class Payment
{
    public int Id { get; private set; }
    public int StayId { get; set; }
    public decimal Amount { get; set; }
    public string Method { get; set; } = "";
    public DateOnly Date { get; set; }
    private Payment() { }
    public Stay Stay { get; set; } = null!;
}