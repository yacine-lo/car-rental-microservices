package fr.mlsd.carservice;

import jakarta.persistence.Column;
import jakarta.persistence.Embeddable;

/** Période de location, envoyée dans le corps de la requête PUT. */
@Embeddable
public class Dates {

	@Column(name = "begin_date")
	private String begin;

	@Column(name = "end_date")
	private String end;

	public Dates() {
	}

	public Dates(String begin, String end) {
		this.begin = begin;
		this.end = end;
	}

	public String getBegin() { return begin; }
	public void setBegin(String begin) { this.begin = begin; }

	public String getEnd() { return end; }
	public void setEnd(String end) { this.end = end; }
}
