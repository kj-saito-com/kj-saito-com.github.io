package rental;

import java.util.ArrayList;
import java.util.List;

/** 問い合わせの保存先。ここでは、メモリにためる。 */
public class InquiryRepository {
    private final List<Inquiry> saved = new ArrayList<>();

    public void save(Inquiry q) {
        saved.add(q);
    }

    public List<Inquiry> all() {
        return List.copyOf(saved);
    }
}
