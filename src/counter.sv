`default_nettype none

module counter #(
    parameter int WIDTH = 8
) (
    input  logic [WIDTH-1:0] din,
    input  logic             ena,
    input  logic             clk,
    input  logic             rst_n,
    input  logic             load,
    output logic [WIDTH-1:0] dout
);

    always_ff @(posedge clk) begin
        if (!rst_n) begin
            dout <= '0;
        end else if (load) begin
            dout <= din;
        end else if (ena) begin
            dout <= dout + 1'b1;
        end
    end

endmodule : counter
