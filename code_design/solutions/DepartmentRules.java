public class DepartmentRules {
    enum Department { OFFICE, LAB }
    enum Item { PC, OTHER }
    record ApprovalInput(Item item, int amount) {}

    static String usingConditions(Department department, ApprovalInput input) {
        if (input.item() == Item.PC) {
            return "情報システム部門";
        }
        if (department == Department.LAB && input.amount() >= 30_000) {
            return "研究責任者";
        }
        return input.amount() >= 50_000 ? "部長" : "課長";
    }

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

    public static void main(String[] args) {
        int failed = compare(Department.OFFICE, new OfficeRule(), Item.OTHER, 30_000);
        failed += compare(Department.LAB, new LabRule(), Item.OTHER, 30_000);
        failed += compare(Department.LAB, new LabRule(), Item.OTHER, 29_999);
        failed += compare(Department.LAB, new LabRule(), Item.PC, 30_000);
        if (failed > 0) {
            throw new AssertionError("部門別の条件を確認してください");
        }
    }

    private static int compare(Department department, ApprovalRule rule, Item item, int amount) {
        var input = new ApprovalInput(item, amount);
        String expected = usingConditions(department, input);
        String actual = rule.approverFor(input);
        boolean matches = expected.equals(actual);
        System.out.printf("%s %s %s %d円: %s%n",
                matches ? "OK" : "NG", department, item, amount, actual);
        return matches ? 0 : 1;
    }
}
