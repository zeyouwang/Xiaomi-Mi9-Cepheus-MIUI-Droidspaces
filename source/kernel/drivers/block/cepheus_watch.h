static bool cepheus_watch(const char *name)
{
	static const char * const watched[] = {
		"adsp_loader_dlkm",
		"apr_dlkm",
		"cs35l41_dlkm",
		"exfat",
		"hdmi_dlkm",
		"machine_dlkm",
		"mbhc_dlkm",
		"mpq_adapter",
		"mpq_dmx_hw_plugin",
		"native_dlkm",
		"pinctrl_wcd_dlkm",
		"platform_dlkm",
		"q6_dlkm",
		"q6_notifier_dlkm",
		"q6_pdr_dlkm",
		"rdbg",
		"rmnet_perf",
		"rmnet_shs",
		"stub_dlkm",
		"swr_ctrl_dlkm",
		"swr_dlkm",
		"tas2557_dlkm",
		"tas256x_dlkm",
		"tfa98xx_dlkm",
		"tspp",
		"usf_dlkm",
		"wcd934x_dlkm",
		"wcd9360_dlkm",
		"wcd9xxx_dlkm",
		"wcd_core_dlkm",
		"wcd_spi_dlkm",
		"wglink_dlkm",
		"wlan",
		"wsa881x_dlkm",
	};
	size_t i;

	for (i = 0; i < ARRAY_SIZE(watched); i++)
		if (!strcmp(name, watched[i]))
			return true;
	return false;
}
