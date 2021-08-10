<template>
	<div>
		<v-fade-transition>
			<div class="overlay-background" v-show="activePlot != null"></div>
		</v-fade-transition>
		<div
			class="overlay"
			:style="activePlot == null ? 'pointer-events: none' : ''"
		>
			<v-navigation-drawer
				hide-overlay
				stateless
				:value="activePlot != null"
			>
				<v-btn>TEST</v-btn>
			</v-navigation-drawer>
			<v-fade-transition>
				<div class="overlay-content">
					<v-card
						style="width: 75%"
						v-if="activePlot != null"
						@click.stop
					>
						<v-card-title class="text-h5 accent white--text">
							<span>{{ name }}</span>
							<v-spacer></v-spacer>
							<v-btn icon @click="$emit('update:activePlot', null)" color="white">
								<v-icon>mdi-close-outline</v-icon>
							</v-btn>
						</v-card-title>

						<simple-line-chart />
					</v-card>
				</div>
			</v-fade-transition>
		</div>
	</div>
</template>

<script lang="ts">
import Vue from 'vue'
import Component from "vue-class-component";
import SimpleLineChart from "../components/SimpleLineChart.vue"

/**
 * Main component for editing plots on the Web UI.
 */
@Component({
    name:"PlotEditView",
    props: {
        name: String,
        activePlot: Object,
    },
    components: {
        SimpleLineChart,
    }
})
export default class PlotEditView extends Vue {

}
</script>