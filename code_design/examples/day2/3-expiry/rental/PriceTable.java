package rental;

import java.util.Map;

/** 料金表。部屋の名前ごとに、1時間あたりの料金（時間単価）を持つ。 */
public class PriceTable {
    private final Map<String, Integer> hourlyPrices;

    public PriceTable(Map<String, Integer> hourlyPrices) {
        this.hourlyPrices = Map.copyOf(hourlyPrices);
    }

    // 料金は、時間単価 × 時間
    public int priceFor(Room room, TimeSlot slot) {
        return hourlyPrices.get(room.name()) * slot.minutes() / 60;
    }
}
