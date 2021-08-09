<template>
	<div>
		<v-row align-content="center">
			<v-col cols="4"></v-col>
			<v-col cols="2">
				<v-card class="d-flex justify-center mb-6" flat>
					<v-btn
						color="accent"
						@click="
							$emit(
								'update:numberOfDisplayedPlots',
								displayMorePlots
							)
						"
						>Display More Plots</v-btn
					>
				</v-card>
			</v-col>
			<v-col cols="2">
				<v-card class="d-flex justify-center mb-6" flat>
					<v-btn
						color="accent"
						@click="
							$emit(
								'update:numberOfDisplayedPlots',
								displayLessPlots
							)
						"
						>Display Less Plots</v-btn
					>
				</v-card>
			</v-col>
			<v-col cols="4"></v-col>
		</v-row>
	</div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";

/**
 * Main component for changing the number of displayed plots on the Web UI.
 */
@Component({
	name: "NumberOfPlotsButtons",
	props: {
		numberOfDisplayedPlots: Number,
		defaultNumberOfPlots: Number,
		maxNumberOfPlots: Number,
	},
})
export default class NumberOfPlotsButtons extends Vue {
	/**
	 * Increase the number of shown plots on the Web UI.
	 */
	get displayMorePlots(): number {
		let tempNumberOfPlots: number =
			this.$props.numberOfDisplayedPlots +
			this.$props.defaultNumberOfPlots;

		if (tempNumberOfPlots > this.$props.maxNumberOfPlots) {
			tempNumberOfPlots = this.$props.maxNumberOfPlots;
		}
		return tempNumberOfPlots;
	}
	/**
	 * Decrease the number of shown plots on the Web UI.
	 */
	get displayLessPlots(): number {
		let tempNumberOfPlots: number = this.$props.numberOfDisplayedPlots;
		if (tempNumberOfPlots % this.$props.defaultNumberOfPlots != 0) {
			tempNumberOfPlots -=
				tempNumberOfPlots % this.$props.defaultNumberOfPlots;
		} else {
			tempNumberOfPlots -= this.$props.defaultNumberOfPlots;
		}

		if (tempNumberOfPlots < this.$props.defaultNumberOfPlots) {
			tempNumberOfPlots = this.$props.defaultNumberOfPlots;
		}
		return tempNumberOfPlots;
	}
}
</script>