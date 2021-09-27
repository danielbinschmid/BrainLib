<template>
    <div>
        <compute-plot-form
            @compute="addPlot"
            :plotNames="allPlotNames"
            :isInSidebar="false"
        />

        <br />

        <v-container fluid>
            <pagination
                title="Plots"
                :items="plots"
                :orderings="plotOrderings"
                :stringify="stringifyPlot"
                :pageSize.sync="plotsPageSize"
            >
                <template v-slot:default="{ item }">
                    <plot-card
                        :plot="item"
                        @selectPlot="activePlot = item"
                        @update:minimized="item.minimized = $event"
                        @deletePlot="deletePlot"
                    />
                </template>
            </pagination>
        </v-container>

        <plot-edit-view
            :activePlot="activePlot"
            @closePlot="activePlot = null"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { getExampleDataFrame } from "../../data/ExampleDataFrames";
import { Component, Prop } from "vue-property-decorator";
import { Plot } from "../../data/Plot";
import * as api from "../../data/api";
import { getPlots, deletePlot, addPlot } from "../../api";
import ComputePlotForm from "./ComputePlotForm.vue";
import PlotCard from "./PlotCard.vue";
import PlotEditView from "./PlotEditView.vue";
import Pagination from "../Pagination.vue";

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
                items.sort((a, b) => a.name.localeCompare(b.name)),
        },
    ];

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
        if (this.plots.length > 0) {
            console.log(this.plots[0].name);
        }
        return this.plots.map((data) => {
            return data.name?.replace(/\s/g, "");
        });
    }

    /**
     * Adds a new plot to the data.
     *
     * @param plot id, executionID, type and data of plot to create
     */
    private async addPlot(plot: Plot): Promise<void> {
        const plotBody = {
            name: plot.name,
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
     * Load all plots into the Web-UI.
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
        return plot.name + ": " + plot.type;
    }

    /**
     * Getter for the page size
     */
    private get plotsPageSize(): number {
        return this.$store.state.persist.plotsPageSize;
    }

    /**
     * Setter for the page size
     */
    private set plotsPageSize(value: number) {
        this.$store.commit("setPlotsPageSize", value);
    }
}
</script>
