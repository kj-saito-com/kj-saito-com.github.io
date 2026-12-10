public class PurchasingConnection {
    static class NewAdapter implements PurchasePorts.Gateway {
        private final PurchasePorts.NewApi api;

        NewAdapter(PurchasePorts.NewApi api) {
            this.api = api;
        }

        public PurchasePorts.Receipt send(PurchasePorts.PurchaseOrder order) {
            var request = new PurchasePorts.NewRequest(order.requestId(), order.amountYen());
            var reply = api.create(request);
            return new PurchasePorts.Receipt(reply.ticket());
        }
    }

    private static PurchasePorts.Receipt requestPurchase(PurchasePorts.Gateway gateway) {
        return gateway.send(new PurchasePorts.PurchaseOrder(42, 30_000));
    }

    public static void main(String[] args) {
        var oldApi = new PurchasePorts.LegacyApi();
        var newApi = new PurchasePorts.NewApi();
        var legacy = requestPurchase(new PurchasePorts.LegacyAdapter(oldApi));
        var current = requestPurchase(new NewAdapter(newApi));

        boolean oldPassed = "42:30000".equals(oldApi.lastRequest) && "L-42".equals(legacy.number());
        boolean newPassed = new PurchasePorts.NewRequest(42, 30_000).equals(newApi.received)
                && "N-42".equals(current.number());
        System.out.println((oldPassed ? "OK" : "NG") + " 旧API");
        System.out.println((newPassed ? "OK" : "NG") + " 新API");
        if (!oldPassed || !newPassed) {
            throw new AssertionError("APIに渡す値と返す受付番号を確認してください");
        }
    }
}
