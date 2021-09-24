<template>
    <div>
        <compute-plot-form
            @compute="addPlot"
            :dataFrame="exampleDataFrame"
            :plotNames="allPlotNames"
            :isInSidebar="false"
        />

        <br />

        <v-container fluid>
            <pagination
                :items="plots"
                :stringify="stringifyPlot"
                :orderings="plotOrderings"
            >
                <template v-slot:default="{ item }">
                    <plot-card
                        :plot="item"
                        :dataFrame="exampleDataFrame"
                        @selectPlot="activePlot = item"
                        @update:minimized="item.minimized = $event"
                        @deletePlot="deletePlot"
                    />
                </template>
            </pagination>
        </v-container>

        <plot-edit-view
            :activePlot="activePlot"
            :dataFrame="exampleDataFrame"
            @closePlot="activePlot = null"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import { getExampleDataFrame } from "../../data/ExampleDataFrames";
import { Plot } from "../../data/Plot";
import * as api from "../../data/api";
import { getPlots, deletePlot, addPlot } from "../../api";
import ComputePlotForm from "./ComputePlotForm.vue";
import PlotCard from "./PlotCard.vue";
import PlotEditView from "./PlotEditView.vue";
import Pagination from "../Pagination.vue";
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
        Pagination,
    },
})
export default class PlotsLayout extends Vue {
    private plotsData: Plot[] = [];
    private activePlot: Plot | null = null;

    exampleDataFrame: api.DataFrame = getExampleDataFrame();

    private readonly plotOrderings = [
        {
            name: "Last updated",
            order: (items: Plot[]) => items,
        },
        {
            name: "Id",
            order: (items: Plot[]) =>
                items.sort((a, b) =>
                    a.data["Name of Plot"].localeCompare(b.data["Name of Plot"])
                ),
        },
    ];

    /**
     * Available data for plot and input form rendering.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    /**
     * Getter for the plots' data.
     *
     * @returns the Plot[] list of plots' data
     */
    get plots(): Plot[] {
        return this.plotsData;
    }

    /**
     * Getter for all existing plot names without whitespaces.
     *
     * @returns the list of all plot names without whitespaces
     */
    get allPlotNames(): string[] {
        return this.plots.map((data) => {
            return data.id.replace(/\s/g, "");
        });
    }

    /**
     * Adds a new plot to the data.
     *
     * @param plot id, executionID, type and data of plot to create
     */
    private async addPlot(plot: Plot): Promise<void> {
        const plotBody = {
            executionID: plot.executionID,
            type: plot.type,
            data: plot.data,
        };
        await addPlot(plot.id, plotBody);
        this.loadPlots();
    }

    /**
     * Deletes the specified plot.
     */
    private async deletePlot(plot: Plot): Promise<void> {
        await deletePlot(plot.id);
        this.plotsData = this.plotsData.filter((item) => item != plot);
    }

    /**
     *
     */
    private async loadPlots(): Promise<void> {
        this.plotsData = ((await getPlots()) ?? []).map((plot) => ({
            ...plot,
            minimized: false,
        }));
    }

    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        this.loadPlots();
    }

    /**
     * Stringifies a plot
     */
    private stringifyPlot(plot: Plot): string {
        return plot.data["Name of Plot"] + ": " + plot.type;
    }
}
</script>
