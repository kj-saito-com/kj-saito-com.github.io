import java.util.ArrayList;
import java.util.List;

public class BeforeExtraction {
    record Submission(int amount, String approver) {}

    private final List<Submission> saved = new ArrayList<>();

    Submission submit(int amount) {
        if (amount <= 0) {
            throw new IllegalArgumentException("金額は正の整数で入力してください");
        }

        String approver = amount >= 100_000 ? "部長" : "課長";
        Submission submission = new Submission(amount, approver);
        saved.add(submission);
        return submission;
    }

    public static void main(String[] args) {
        var service = new BeforeExtraction();
        if (!service.submit(30_000).approver().equals("課長")
                || !service.submit(100_000).approver().equals("部長")
                || service.saved.size() != 2) {
            throw new AssertionError("承認先か保存件数が、変更前の結果と違います");
        }
        System.out.println("確認OK: 3万円は課長、10万円は部長。申請を2件保存");
    }
}
