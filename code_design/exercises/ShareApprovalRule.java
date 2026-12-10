import java.util.ArrayList;
import java.util.List;

public class ShareApprovalRule {
    enum Item { PC, OTHER }

    record ApprovalInput(Item item, int amount) {}
    record Submission(ApprovalInput input, String approver) {}

    static class ApprovalLimits {
        static final int MANAGER_LIMIT = 50_000;
    }

    static class ApprovalRule {
        String approverFor(ApprovalInput input) {
            // TODO: 申請受付の判定を、条件の順序を保ってここへ移す。
            throw new UnsupportedOperationException("判定をここへ移してください");
        }
    }

    static class Preview {
        private final ApprovalRule rule;

        Preview(ApprovalRule rule) {
            this.rule = rule;
        }

        String approverFor(ApprovalInput input) {
            return input.amount() >= ApprovalLimits.MANAGER_LIMIT ? "部長" : "課長"; // プレビューに残った判定
        }
    }

    static class RequestIntake {
        private final ApprovalRule rule;
        private final List<Submission> saved;

        RequestIntake(ApprovalRule rule, List<Submission> saved) {
            this.rule = rule;
            this.saved = saved;
        }

        Submission submit(ApprovalInput input) {
            String approver = determineApprover(input);
            Submission submission = new Submission(input, approver);
            saved.add(submission);
            return submission;
        }

        private String determineApprover(ApprovalInput input) {
            if (input.item() == Item.PC) {
                return "情報システム部門";
            }
            return input.amount() >= ApprovalLimits.MANAGER_LIMIT ? "部長" : "課長";
        }
    }

    public static void main(String[] args) {
        var rule = new ApprovalRule();
        var preview = new Preview(rule);
        var saved = new ArrayList<Submission>();
        var intake = new RequestIntake(rule, saved);
        boolean pc = check(preview, intake, Item.PC, 30_000, "情報システム部門");
        boolean belowLimit = check(preview, intake, Item.OTHER, 49_999, "課長");
        boolean atLimit = check(preview, intake, Item.OTHER, 50_000, "部長");

        if (!pc || !belowLimit || !atLimit || saved.size() != 3) {
            throw new AssertionError("承認先の判定または保存件数を確認してください");
        }
    }

    private static boolean check(
            Preview preview, RequestIntake intake, Item item, int amount, String expected) {
        var input = new ApprovalInput(item, amount);
        String displayed = preview.approverFor(input);
        Submission saved = intake.submit(input);
        boolean passed = expected.equals(displayed)
                && expected.equals(saved.approver())
                && input.equals(saved.input());
        System.out.printf("%s %s %d円: 表示=%s / 保存=%s%n",
                passed ? "OK" : "NG", item, amount, displayed, saved.approver());
        return passed;
    }
}
