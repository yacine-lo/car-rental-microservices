package fr.mlsd.rentalservice;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

import tools.jackson.databind.json.JsonMapper;

@Component
public class RedisRentalEventPublisher implements RentalEventPublisher {

	public static final String QUEUE = "rental-events";
	private static final Logger log = LoggerFactory.getLogger(RedisRentalEventPublisher.class);

	private final StringRedisTemplate redis;
	private final JsonMapper json;

	public RedisRentalEventPublisher(StringRedisTemplate redis, JsonMapper json) {
		this.redis = redis;
		this.json = json;
	}

	@Override
	public void publish(RentalEvent event) {
		try {
			redis.opsForList().leftPush(QUEUE, json.writeValueAsString(event));
			log.info("Événement publié : {} location {}", event.type(), event.rentalId());
		} catch (RuntimeException e) {
			log.warn("Impossible de publier l'événement {} : {}", event.type(), e.getMessage());
		}
	}
}
