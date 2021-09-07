<template>
    <div>
        <compute-plot-form @compute="computePlot" :dataFrame="dataFrame" />

        <v-container fluid>
            <v-row>
                <v-col
                    class="shrink"
                    v-for="(plot, index) in plots"
                    :key="index"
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
                    />
                </v-col>
            </v-row>
            <v-row class="text-center d-flex align-center justify-space-around">
                <v-btn color="accent" @click="displayMorePlots"
                    >Display More Plots</v-btn
                >
                <v-btn color="accent" @click="displayLessPlots"
                    >Display Less Plots</v-btn
                >
            </v-row>
        </v-container>

        <plot-edit-view
            :activePlot="activePlot"
            @closePlot="activePlot = null"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import ComputePlotForm from "../components/ComputePlotForm.vue";
import PlotCard from "../components/PlotCard.vue";
import PlotEditView from "../components/PlotEditView.vue";
import exampleData, { IPlot } from "../data/Plot";
import { PlotType } from "../components/PlotType";
import * as api from "../data/api";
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
    private formData!: Map<
        string,
        string | number | boolean | string[] | number[] | boolean[]
    >;

    /**
     * Available data for plot and input form rendering.
     */
    @Prop()
    dataFrame!: api.DataFrame;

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
    computePlot(
        formData: Map<
            string,
            string | number | boolean | string[] | number[] | boolean[]
        >
    ): void {
        this.formData = formData;
        console.log(this.formData);
        this.plotsData.push({
            name: "Test: " + this.plotsData.length,
            type: PlotType.LINE_CHART,
            minimized: false,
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
}
</script>
