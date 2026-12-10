import java.util.ArrayList;
import java.util.List;

public class ApprovalNotifications {
    record Approval(long requestId, int amountYen) {}

    interface ApprovalListener {
        void approved(Approval event);
    }

    static class PurchasingListener implements ApprovalListener {
        private final PurchasePorts.Gateway gateway;

        PurchasingListener(PurchasePorts.Gateway gateway) {
            this.gateway = gateway;
        }

        public void approved(Approval event) {
            gateway.send(new PurchasePorts.PurchaseOrder(event.requestId(), event.amountYen()));
        }
    }

    static class ApplicantNotice implements ApprovalListener {
        private final List<Long> sent = new ArrayList<>();

        public void approved(Approval event) {
            sent.add(event.requestId());
        }
    }

    static class ApprovalService {
        private final List<ApprovalListener> listeners;
        private boolean approved;

        ApprovalService(List<ApprovalListener> listeners) {
            this.listeners = List.copyOf(listeners);
        }

        void approve(Approval event) {
            if (approved) {
                return;
            }
            approved = true;
            for (ApprovalListener listener : listeners) {
                listener.approved(event);
            }
        }
    }

    public static void main(String[] args) {
        var api = new PurchasePorts.LegacyApi();
        var notice = new ApplicantNotice();
        var recorded = new ArrayList<Approval>();
        var approval = new ApprovalService(List.of(
                new PurchasingListener(new PurchasePorts.LegacyAdapter(api)),
                notice,
                recorded::add));
        var event = new Approval(42, 30_000);

        approval.approve(event);
        approval.approve(event);

        boolean purchasing = check("購買", "42:30000".equals(api.lastRequest) && api.calls == 1);
        boolean applicant = check("申請者", notice.sent.equals(List.of(42L)));
        boolean recording = check("追加した記録係", recorded.equals(List.of(event)));
        if (!purchasing || !applicant || !recording) {
            throw new AssertionError("登録した通知先への連絡を確認してください");
        }
    }

    private static boolean check(String label, boolean passed) {
        System.out.println((passed ? "OK " : "NG ") + label);
        return passed;
    }
}
