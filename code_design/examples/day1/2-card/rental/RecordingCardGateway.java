package rental;

import java.util.ArrayList;
import java.util.List;

/** カード会社には接続せず、呼ばれた内容を記録するだけの、確認用の部品。 */
public class RecordingCardGateway implements CardGateway {
    private final List<String> calls = new ArrayList<>();

    @Override
    public void charge(String reservationId, String cardToken, int amount) {
        calls.add("請求 " + reservationId + " " + cardToken + " " + amount + "円");
    }

    @Override
    public void refund(String reservationId, int amount) {
        calls.add("返金 " + reservationId + " " + amount + "円");
    }

    public List<String> calls() { return List.copyOf(calls); }
}
