final class PurchasePorts {
    record PurchaseOrder(long requestId, int amountYen) {}
    record Receipt(String number) {}

    interface Gateway {
        Receipt send(PurchaseOrder order);
    }

    static class LegacyApi {
        String lastRequest;
        int calls;

        String submit(String requestNumber, int priceYen) {
            calls++;
            lastRequest = requestNumber + ":" + priceYen;
            return "L-" + requestNumber;
        }
    }

    static class LegacyAdapter implements Gateway {
        private final LegacyApi api;

        LegacyAdapter(LegacyApi api) {
            this.api = api;
        }

        public Receipt send(PurchaseOrder order) {
            return new Receipt(api.submit(Long.toString(order.requestId()), order.amountYen()));
        }
    }

    record NewRequest(long applicationId, int totalYen) {}
    record NewReply(String ticket) {}

    static class NewApi {
        NewRequest received;

        NewReply create(NewRequest request) {
            received = request;
            return new NewReply("N-" + request.applicationId());
        }
    }
}
