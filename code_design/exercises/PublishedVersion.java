import java.util.ArrayList;
import java.util.List;

public class PublishedVersion {
    enum Item { PC, OTHER }

    record ApprovalInput(Item item, int amount) {}
    record Submission(ApprovalInput input, String approver) {}

    static class ApprovalLimits {
        static final int MANAGER_LIMIT = 50_000;
    }

    static class Preview {
        String approverFor(ApprovalInput input) {
            return input.amount() >= ApprovalLimits.MANAGER_LIMIT ? "部長" : "課長"; // プレビューに残った判定
        }
    }

    static class RequestIntake {
        private final List<Submission> saved;

        RequestIntake(List<Submission> saved) {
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
        var preview = new Preview();
        var intake = new RequestIntake(new ArrayList<>());
        var input = new ApprovalInput(Item.PC, 30_000);

        System.out.println("プレビュー: " + preview.approverFor(input));
        System.out.println("保存された申請: " + intake.submit(input).approver());
    }
}
