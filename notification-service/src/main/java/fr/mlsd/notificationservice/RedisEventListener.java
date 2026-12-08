package fr.mlsd.notificationservice;

import java.time.Duration;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.SmartLifecycle;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

/**
 * Récepteur : lit en boucle la liste Redis "rental-events" (BRPOP, bloquant).
 * Les événements publiés pendant que ce service est arrêté restent dans Redis
 * et sont traités au redémarrage.
 */
@Component
@ConditionalOnProperty(name = "notification.listener.enabled", havingValue = "true")
public class RedisEventListener implements SmartLifecycle {

	static final String QUEUE = "rental-events";
	private static final Logger log = LoggerFactory.getLogger(RedisEventListener.class);

	private final StringRedisTemplate redis;
	private final NotificationService notifications;
	private volatile boolean running;
	private Thread worker;

	public RedisEventListener(StringRedisTemplate redis, NotificationService notifications) {
		this.redis = redis;
		this.notifications = notifications;
	}

	@Override
	public void start() {
		running = true;
		worker = new Thread(this::loop, "redis-event-listener");
		worker.start();
	}

	private void loop() {
		log.info("Écoute de la file Redis '{}'", QUEUE);
		while (running) {
			try {
				String event = redis.opsForList().rightPop(QUEUE, Duration.ofSeconds(2));
				if (event != null) {
					notifications.handle(event);
				}
			} catch (RuntimeException e) {
				if (!running) {
					break;
				}
				log.warn("Redis indisponible ({}), nouvel essai dans 3 s", e.getMessage());
				sleep(3000);
			}
		}
	}

	private static void sleep(long ms) {
		try {
			Thread.sleep(ms);
		} catch (InterruptedException e) {
			Thread.currentThread().interrupt();
		}
	}

	@Override
	public void stop() {
		running = false;
		if (worker != null) {
			worker.interrupt();
		}
	}

	@Override
	public boolean isRunning() {
		return running;
	}
}
