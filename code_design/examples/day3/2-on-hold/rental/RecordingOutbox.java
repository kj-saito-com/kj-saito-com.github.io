package rental;

import java.util.ArrayList;
import java.util.List;

/** 送った返信を記録するだけの部品。結果を確かめるときに使う。 */
public class RecordingOutbox implements Outbox {
    private final List<String> sent = new ArrayList<>();

    @Override
    public void send(Inquiry q, String text) {
        sent.add(q.customer().name() + "：" + text);
    }

    public List<String> sent() { return List.copyOf(sent); }
}
