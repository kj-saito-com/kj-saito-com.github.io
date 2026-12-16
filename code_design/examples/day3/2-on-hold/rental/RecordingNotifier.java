package rental;

import java.util.ArrayList;
import java.util.List;

/** 知らせた内容を記録するだけの部品。結果を確かめるときに使う。 */
public class RecordingNotifier implements Notifier {
    private final List<String> calls = new ArrayList<>();

    @Override
    public void toAssignee(Inquiry q, String text) {
        calls.add("担当 " + q.assignee().name() + "：" + text);
    }

    @Override
    public void toManager(Inquiry q, String text) {
        calls.add("責任者：" + text);
    }

    public List<String> calls() { return List.copyOf(calls); }
}
