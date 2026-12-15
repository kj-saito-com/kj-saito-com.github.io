public class WiringApproval {
    enum Department { OFFICE, LAB }
    enum Item { PC, OTHER }
    record ApprovalInput(Item item, int amount) {}
    record Submission(ApprovalInput input, String approver) {}

    interface ApprovalRule {
        String approverFor(ApprovalInput input);
    }

    static class OfficeRule implements ApprovalRule {
        public String approverFor(ApprovalInput input) {
            if (input.item() == Item.PC) {
                return "情報システム部門";
            }
            return input.amount() >= 50_000 ? "部長" : "課長";
        }
    }

    static class LabRule implements ApprovalRule {
        private final ApprovalRule standard = new OfficeRule();

        public String approverFor(ApprovalInput input) {
            if (input.item() != Item.PC && input.amount() >= 30_000) {
                return "研究責任者";
            }
            return standard.approverFor(input);
        }
    }

    static ApprovalRule ruleFor(Department department) {
        return switch (department) {
            case OFFICE -> new OfficeRule();
            case LAB -> new LabRule();
        };
    }

    static class RequestIntake {
        private final ApprovalRule rule;

        RequestIntake(ApprovalRule rule) {
            // TODO: 呼び出し側から受け取ったルールを使う。
            this.rule = new OfficeRule();
        }

        Submission prepare(ApprovalInput input) {
            return new Submission(input, rule.approverFor(input));
        }
    }

    static class RecordingRule implements ApprovalRule {
        private ApprovalInput received;

        public String approverFor(ApprovalInput input) {
            received = input;
            return "代役の承認先";
        }
    }

    public static void main(String[] args) {
        var input = new ApprovalInput(Item.OTHER, 30_000);
        var office = new RequestIntake(ruleFor(Department.OFFICE));
        var lab = new RequestIntake(ruleFor(Department.LAB));
        var replacement = new RecordingRule();
        var intake = new RequestIntake(replacement);

        boolean regular = check("管理部門", "課長".equals(office.prepare(input).approver()));
        boolean specialized = check("研究部門", "研究責任者".equals(lab.prepare(input).approver()));
        var submission = intake.prepare(input);
        boolean delegated = check("テストの代役",
                input.equals(replacement.received) && input.equals(submission.input())
                        && "代役の承認先".equals(submission.approver()));
        if (!regular || !specialized || !delegated) {
            throw new AssertionError("受付に渡すルールを確認してください");
        }
    }

    private static boolean check(String label, boolean passed) {
        System.out.println((passed ? "OK " : "NG ") + label);
        return passed;
    }
}
