<template>
    <div>
        <br />

        <compute-plot-form :compute="addMoreExamplePlots" />

        <br />

        <v-container fluid>
            <v-row>
                <v-col
                    class="shrink"
                    v-for="(plot, index) in plots"
                    :key="plot.name"
                    xl="3"
                    lg="4"
                    md="6"
                    sm="12"
                    xs="12"
                >
                    <plot-card
                        :isVisible="index < numberOfPlots"
                        :plot="plot"
                        @selectPlot="activePlot = plot"
                        @update:minimized="plot.minimized = $event"
                        @deletePlot="deletePlot"
                    />
                </v-col>
            </v-row>

            <br />
            <br />
            <br />

            <v-row class="text-center d-flex align-center justify-space-around">
                <v-btn color="accent" @click="displayMorePlots"
                    >Display More Plots</v-btn
                >
                <v-btn color="accent" @click="displayLessPlots"
                    >Display Less Plots</v-btn
                >
            </v-row>

            <br />
            <br />
        </v-container>

        <plot-edit-view
            :activePlot="activePlot"
            @closePlot="activePlot = null"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import ComputePlotForm from "./ComputePlotForm.vue";
import PlotCard from "./PlotCard.vue";
import PlotEditView from "./PlotEditView.vue";
import exampleData, { IPlot } from "@/data/Plot";
import { PlotType } from "@/data/PlotType";
/**
 * Main component of the plots' layout for the Web UI.
 */
@Component({
    name: "PlotsLayout",
    components: {
        ComputePlotForm,
        PlotCard,
        PlotEditView,
    },
})
export default class PlotsLayout extends Vue {
    private plotsData: IPlot[] = [];
    private activePlot: IPlot | null = null;
    private numberOfDisplayedPlots = 6;
    private defaultNumberOfPlots = 6;

    /**
     * Getter for the plots' data.
     */
    get plots(): IPlot[] {
        return this.plotsData;
    }
    /**
     * Returns true if there is no plots' data available.
     */
    get isPlotsDataEmpty(): boolean {
        return this.plotsData != null && this.plotsData.length != 0
            ? false
            : true;
    }
    /**
     * Getter of the number of plots, which should be displayed on the Web UI.
     */
    get numberOfPlots(): number {
        return this.numberOfDisplayedPlots;
    }

    /**
     * Increase the number of shown plots on the Web UI.
     */
    displayMorePlots(): void {
        this.numberOfDisplayedPlots += this.defaultNumberOfPlots;

        if (this.numberOfPlots > this.plots.length) {
            this.numberOfDisplayedPlots = this.plots.length;
        }
    }
    /**
     * Decrease the number of shown plots on the Web UI.
     */
    displayLessPlots(): void {
        if (this.numberOfPlots % this.defaultNumberOfPlots != 0) {
            this.numberOfDisplayedPlots -=
                this.numberOfPlots % this.defaultNumberOfPlots;
        } else {
            this.numberOfDisplayedPlots -= this.defaultNumberOfPlots;
        }

        if (this.numberOfPlots < this.defaultNumberOfPlots) {
            this.numberOfDisplayedPlots = this.defaultNumberOfPlots;
        }
    }

    /**
     * Add more examples of plots to the Web UI.
     */
    addMoreExamplePlots(): void {
        this.plotsData.push({
            name: "Test: " + this.plotsData.length,
            type: PlotType.LINE_CHART,
            minimized: false,
            columnSize: 4,
        });
        this.numberOfDisplayedPlots = this.plotsData.length;
    }

    /**
     * Vue: Run code after an instance is created.
     * (Loading the example data into the array before rendering the page.)
     */
    created(): void {
        this.plotsData = exampleData();
    }

    /**
     * Deletes the specified plot.
     */
    deletePlot(plot: IPlot): void {
        const arrayPosition = this.plots.indexOf(plot);
        this.plots.splice(arrayPosition, 1);
    }
}
</script>
