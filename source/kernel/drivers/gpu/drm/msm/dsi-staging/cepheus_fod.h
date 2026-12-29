/* SPDX-License-Identifier: GPL-2.0-only */
/*
 * Internal helper for dsi_panel.c, CONFIG_MACH_XIAOMI_CEPHEUS only.
 * Copy both FOD-to-doze sequences from this panel's own device tree.
 * Their lifetime is the panel lifetime. There is no allocation or property
 * lookup on the vblank path and no change to the generic DSI set numbering.
 */
struct cepheus_fod_sequence {
	struct dsi_panel_cmd_set set;
	struct dsi_cmd_desc desc[8];
	u8 payload[8][3];
};

struct cepheus_fod_pair {
	struct dsi_panel *owner;
	struct cepheus_fod_sequence hbm, lbm;
	unsigned int sample;
};

/* SPDX-License-Identifier: GPL-2.0-only */
/*
 * Keep the generic panel type and its public ABI intact. The existing
 * get/put paths own this registration. Access is limited to the same
 * panel lifetime and locking as the commands stored in the panel.
 */
static void cepheus_fod_drop(struct device *dev, void *res)
{
	/* Both descriptors and their storage are part of the managed object. */
}

static int cepheus_fod_match(struct device *dev, void *res, void *owner)
{
	struct cepheus_fod_pair *pair = res;

	return pair->owner == owner;
}

static struct cepheus_fod_pair *cepheus_fod_state(struct dsi_panel *panel)
{
	if (!panel || !panel->parent)
		return NULL;
	return devres_find(panel->parent, cepheus_fod_drop,
			   cepheus_fod_match, panel);
}

static void cepheus_fod_release(struct dsi_panel *panel)
{
	if (panel && panel->parent)
		devres_release(panel->parent, cepheus_fod_drop,
			       cepheus_fod_match, panel);
}

static bool cepheus_fod_decode(struct cepheus_fod_sequence *seq,
		struct dsi_parser_utils *u, const char *name,
		const char *state_name, enum dsi_cmd_set_type type)
{
	static const u8 sizes[] = { 2, 3, 3, 2, 2, 2, 2, 3 };
	static const char lp[] = "dsi_lp_mode";
	const char *mode;
	const u8 *p;
	unsigned int i;
	int n = 0, m = 0;

	p = u->get_property(u->data, name, &n);
	mode = u->get_property(u->data, state_name, &m);
	if (!p || !mode || m != (int)sizeof(lp) || memcmp(mode, lp, sizeof(lp)))
		return false;

	/* Admit only the complete LP sequence layout on the verified panels. */
	for (i = 0; i < ARRAY_SIZE(sizes); i++) {
		struct dsi_cmd_desc *d = &seq->desc[i];

		if (n < 7 + sizes[i] || p[0] != 0x39 ||
		    p[1] != (i == 0 || i == 7) || p[2] || p[3] ||
		    p[5] || p[6] != sizes[i])
			return false;
		d->msg.type = p[0];
		d->last_command = p[1];
		d->msg.channel = p[2];
		d->msg.flags = 0;
		d->msg.ctrl = 0;
		d->post_wait_ms = d->msg.wait_ms = p[4];
		d->msg.tx_len = sizes[i];
		memcpy(seq->payload[i], p + 7, sizes[i]);
		d->msg.tx_buf = seq->payload[i];
		p += 7 + sizes[i];
		n -= 7 + sizes[i];
	}
	if (n || seq->payload[6][0] != 0xb7)
		return false;
	seq->set.type = type;
	seq->set.state = DSI_CMD_SET_STATE_LP;
	seq->set.count = ARRAY_SIZE(sizes);
	seq->set.cmds = seq->desc;
	return true;
}

static void cepheus_fod_prepare(struct dsi_panel *panel)
{
	struct cepheus_fod_pair *pair;

	if (!panel || !panel->parent || cepheus_fod_state(panel) ||
	    !panel->fod_dimlayer_enabled ||
	    !panel->elvss_dimming_check_enable || !panel->utils.get_property ||
	    !panel->utils.data || !panel->elvss_dimming_cmds.enabled ||
	    panel->elvss_dimming_cmds.cmds_rlen != 1)
		return;

	pair = devres_alloc(cepheus_fod_drop, sizeof(*pair), GFP_KERNEL);
	if (!pair)
		return;
	if (!cepheus_fod_decode(&pair->hbm, &panel->utils,
			"qcom,mdss-dsi-dispparam-hbm-fod-off-doze-hbm-on-command",
			"qcom,mdss-dsi-dispparam-hbm-fod-off-doze-hbm-on-command-state",
			DSI_CMD_SET_DOZE_HBM) ||
	    !cepheus_fod_decode(&pair->lbm, &panel->utils,
			"qcom,mdss-dsi-dispparam-hbm-fod-off-doze-lbm-on-command",
			"qcom,mdss-dsi-dispparam-hbm-fod-off-doze-lbm-on-command-state",
			DSI_CMD_SET_DOZE_LBM)) {
		devres_free(pair);
		return;
	}
	pair->owner = panel;
	devres_add(panel->parent, pair);
}

static bool cepheus_elvss_target(const struct dsi_panel_cmd_set *set,
		unsigned int idx)
{
	if (!set->cmds || set->count <= idx ||
	    set->cmds[idx].msg.tx_len != 2 || !set->cmds[idx].msg.tx_buf)
		return false;
	return ((const u8 *)set->cmds[idx].msg.tx_buf)[0] == 0xb7;
}

bool dsi_panel_cepheus_elvss_ok(const struct dsi_panel *panel)
{
	return cepheus_elvss_target(&panel->hbm_fod_on, 4) &&
	       cepheus_elvss_target(&panel->hbm_fod_off, 6);
}

/* A panel can report zero. Keep validity separate from the low octet. */
void dsi_panel_cepheus_elvss(struct dsi_panel *panel, int sample)
{
	struct cepheus_fod_pair *pair = cepheus_fod_state(panel);

	if (pair)
		WRITE_ONCE(pair->sample,
				sample < 0 || sample > 255 ? 0U : 256U + sample);
}

/* Only called in the FOD overlay exit branch, with panel_lock held. */
struct dsi_panel_cmd_set *dsi_panel_cepheus_doze(struct dsi_panel *panel,
		enum dsi_cmd_set_type type, struct dsi_panel_cmd_set *generic)
{
	struct cepheus_fod_pair *pair = cepheus_fod_state(panel);
	struct cepheus_fod_sequence *seq;
	unsigned int sample;

	if (!pair || !panel->elvss_dimming_check_enable ||
	    !panel->fod_dimlayer_enabled ||
	    (type != DSI_CMD_SET_DOZE_HBM && type != DSI_CMD_SET_DOZE_LBM))
		return generic;
	sample = READ_ONCE(pair->sample);
	if (sample < 256 || sample > 511)
		return generic;
	seq = type == DSI_CMD_SET_DOZE_HBM ? &pair->hbm : &pair->lbm;
	seq->payload[6][1] = (u8)sample;
	return &seq->set;
}

