package com.miru.companion;

import java.io.IOException;
import java.net.URI;
import java.util.List;
import java.util.function.BooleanSupplier;

/** One foreground-service tick; delivery state stays in the existing backend. */
final class ReminderDelivery {
    static String localOrigin(String value) {
        try {
            URI uri = new URI(value);
            if (!"http".equals(uri.getScheme()) || !"127.0.0.1".equals(uri.getHost())
                    || uri.getPort() < 1 || uri.getPort() > 65535 || uri.getUserInfo() != null
                    || uri.getQuery() != null || uri.getFragment() != null
                    || (uri.getPath() != null && !uri.getPath().isEmpty() && !"/".equals(uri.getPath()))) {
                throw new IllegalArgumentException("Use the embedded phone backend");
            }
            return "http://127.0.0.1:" + uri.getPort();
        } catch (Exception error) {
            throw new IllegalArgumentException("Use the embedded phone backend");
        }
    }

    static final class Item {
        final String id, deliveryId, title, leaseToken;
        Item(String id, String deliveryId, String title, String leaseToken) {
            this.id = id;
            this.deliveryId = deliveryId;
            this.title = title;
            this.leaseToken = leaseToken;
        }
    }

    interface Transport {
        List<Item> claim() throws IOException;
        void acknowledge(Item item) throws IOException;
    }

    interface Notifications {
        boolean permitted();
        boolean wasPosted(String deliveryId);
        void post(Item item) throws IOException;
        void remember(String deliveryId) throws IOException;
    }

    static int tick(Transport transport, Notifications notifications, BooleanSupplier active) throws IOException {
        if (!active.getAsBoolean() || !notifications.permitted()) return 0;
        int accepted = 0;
        for (Item item : transport.claim()) {
            if (!active.getAsBoolean() || !notifications.permitted()) break;
            if (!notifications.wasPosted(item.deliveryId)) {
                notifications.post(item);
                // Persist after notify succeeds, and before acknowledging the backend.
                notifications.remember(item.deliveryId);
            }
            if (!active.getAsBoolean()) break;
            transport.acknowledge(item);
            accepted++;
        }
        return accepted;
    }
}
